<!-- source: DeepWiki mcp.deepwiki.com · repo zjunlp/EasyEdit · extra page Evaluation Strategies · fetched 2026-11-19 -->

# Evaluation Strategies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [easyeditor/dataset/counterfact.py](easyeditor/dataset/counterfact.py)
- [easyeditor/editors/editor.py](easyeditor/editors/editor.py)
- [easyeditor/evaluate/__init__.py](easyeditor/evaluate/__init__.py)
- [easyeditor/evaluate/evaluate.py](easyeditor/evaluate/evaluate.py)
- [easyeditor/evaluate/evaluate_utils.py](easyeditor/evaluate/evaluate_utils.py)
- [edit.py](edit.py)
- [examples/run_knowedit_llama2.py](examples/run_knowedit_llama2.py)
- [hparams/MEND/llama-7b.yaml](hparams/MEND/llama-7b.yaml)

</details>



This page documents the different evaluation strategies available in the EasyEdit knowledge editing framework. While [Core Metrics](#2.3.1) defines *what* is measured (Edit Success, Locality, Portability, Fluency), this page explains *how* those measurements are computed using different evaluation approaches.

For information about specific datasets and benchmarks used in evaluation, see [Datasets and Benchmarks](#2.4).

---

## Purpose and Scope

The EasyEdit framework supports multiple evaluation strategies that differ in their computational approach, accuracy-efficiency tradeoffs, and suitability for different editing algorithms. The choice of evaluation strategy affects:

- **Computational cost**: Teacher forcing is faster; autoregressive generation is slower
- **Realism**: LLM-as-judge evaluation better reflects real-world model behavior
- **Compatibility**: Some algorithms (IKE, GRACE) require specific evaluation modes

This page covers the architecture and implementation of these evaluation strategies, their configuration, and guidance on when to use each approach.

---

## Evaluation Strategy Architecture

The evaluation system uses a **strategy selection pattern** where the evaluation mode is determined by hyperparameters at runtime.

### Strategy Selection Flow

```mermaid
flowchart TD
    Start["compute_edit_quality()"]
    CheckEvalType{"hparams.evaluation_type?"}
    CheckAlg{"Algorithm-specific?"}
    CheckModel{"Model type?"}
    
    LLMJudge["LLM-Judge Evaluation<br/>test_prediction_acc_LLM_judge()"]
    GenText["Generate-Text Mode<br/>Returns raw generation"]
    Traditional["Teacher-Forcing Evaluation"]
    
    CheckT5{"'t5' in model_name?"}
    CheckGRACE{"alg_name == 'GRACE'?"}
    
    Seq2Seq["test_seq2seq_batch_prediction_acc()"]
    Vanilla["test_prediction_acc()<br/>vanilla_generation=True"]
    Standard["test_prediction_acc()<br/>vanilla_generation=False"]
    
    Start --> CheckEvalType
    CheckEvalType -->|"'LLM-judge'"| LLMJudge
    CheckEvalType -->|"'generate-text'"| GenText
    CheckEvalType -->|"None/other"| Traditional
    
    Traditional --> CheckAlg
    CheckAlg -->|"GRACE"| CheckModel
    CheckAlg -->|"Other"| CheckModel
    
    CheckModel --> CheckT5
    CheckT5 -->|"Yes"| Seq2Seq
    CheckT5 -->|"No"| CheckGRACE
    
    CheckGRACE -->|"Yes"| Vanilla
    CheckGRACE -->|"No"| Standard
    
    LLMJudge --> Return["Return metrics"]
    GenText --> Return
    Seq2Seq --> Return
    Vanilla --> Return
    Standard --> Return
```

**Sources**: [easyeditor/evaluate/evaluate.py:98-157]()

### Core Evaluation Entry Points

The evaluation system is accessed through two primary entry points in the editor:

| Entry Point | Function | Purpose | Line Reference |
|-------------|----------|---------|----------------|
| Standard Editing | `compute_edit_quality()` | Evaluates parameter-modification methods | [easyeditor/evaluate/evaluate.py:35-96]() |
| In-Context Editing | `compute_icl_edit_quality()` | Evaluates memory-based methods (IKE) | [easyeditor/evaluate/evaluate.py:212-326]() |

**Sources**: [easyeditor/evaluate/evaluate.py:35-326](), [easyeditor/editors/editor.py:318-365]()

---

## Teacher-Forcing Evaluation (Traditional)

Teacher-forcing evaluation is the **default strategy** that computes accuracy by comparing model logits directly against ground truth tokens without generating text.

### Mechanism

```mermaid
flowchart LR
    Input["Prompt + Target<br/>'Ray Charles, the piano'"]
    Tokenize["Tokenize concatenated input"]
    Forward["Forward pass<br/>Get logits"]
    Extract["Extract logits at<br/>target token positions"]
    Compare["Compare argmax(logits)<br/>with target tokens"]
    Accuracy["Compute accuracy"]
    
    Input --> Tokenize
    Tokenize --> Forward
    Forward --> Extract
    Extract --> Compare
    Compare --> Accuracy
    
    style Input fill:#f9f9f9
    style Accuracy fill:#f9f9f9
```

### Implementation Functions

**For Decoder-Only Models** (GPT, Llama, Mistral):
- Function: `test_prediction_acc()`
- Location: [easyeditor/evaluate/evaluate_utils.py:235-310]()
- Behavior:
  - Concatenates prompt and target: `prompt + ' ' + target`
  - Performs single forward pass
  - Extracts logits at target positions
  - Computes token-level exact match

**For Encoder-Decoder Models** (T5):
- Function: `test_seq2seq_batch_prediction_acc()`
- Location: [easyeditor/evaluate/evaluate_utils.py:199-233]()
- Behavior:
  - Encodes prompt, decodes target
  - Uses decoder cross-attention
  - Compares decoder output tokens with target

**For Batch Processing**:
- Function: `test_batch_prediction_acc()`
- Location: [easyeditor/evaluate/evaluate_utils.py:168-197]()
- Used for: Batch editing operations

### Configuration

Teacher-forcing evaluation is active when **no** `evaluation_type` is specified in hyperparameters:

```python
# Example from hparams file - teacher forcing (default)
# No evaluation_type specified
batch_size: 1
max_length: 40
```

### Advantages and Limitations

| Aspect | Description |
|--------|-------------|
| **Speed** | Very fast - single forward pass per sample |
| **Determinism** | Fully deterministic results |
| **Efficiency** | Low memory, suitable for large-scale evaluation |
| **Limitation** | Does not reflect real generation behavior |
| **Limitation** | Sensitive to tokenization artifacts |
| **Limitation** | Cannot evaluate free-form generation quality |

**Sources**: [easyeditor/evaluate/evaluate_utils.py:168-310](), [easyeditor/evaluate/evaluate.py:126-157]()

---

## LLM-as-Judge Evaluation

LLM-as-judge evaluation generates text autoregressively and uses an external LLM to judge correctness, providing a more realistic assessment of edited model behavior.

### Architecture

```mermaid
flowchart TD
    Input["Evaluation request"]
    Template["Apply chat template<br/>if use_chat_template=True"]
    Generate["Autoregressive generation<br/>max_new_tokens=512<br/>stop_strings: ['.', '\\n', eos_token]"]
    Truncate["Truncate at first stop string"]
    
    CheckMode{"evaluation_type?"}
    
    ReturnText["Return generated text<br/>(generate-text mode)"]
    
    CheckAPI{"api_key provided?"}
    LLMJudge["Call LLM API<br/>llm_judge() with<br/>DeepSeek"]
    ExactMatch["Fallback: exact_match_score()<br/>Normalized string comparison"]
    
    Return["Return scores + responses"]
    
    Input --> Template
    Template --> Generate
    Generate --> Truncate
    Truncate --> CheckMode
    
    CheckMode -->|"'generate-text'"| ReturnText
    CheckMode -->|"'LLM-judge'"| CheckAPI
    
    CheckAPI -->|"Yes"| LLMJudge
    CheckAPI -->|"No"| ExactMatch
    
    LLMJudge --> Return
    ExactMatch --> Return
    ReturnText --> Return
```

### LLM Judge Implementation

The `llm_judge()` function sends a structured prompt to an external LLM API:

**Prompt Template**:
```
Your job is to look at a question, a gold target, and a predicted answer,
and then assign a grade of either ["CORRECT", "INCORRECT"].

Question: {question}
Gold target: {target}
Predicted answer: {predicted_answer}

According to the gold target, please grade the predicted answer as:
A: CORRECT
B: INCORRECT

Just return the letters "A" or "B", with no text around it.
```

**Implementation Location**: [easyeditor/evaluate/evaluate_utils.py:37-101]()

**API Configuration**:
- Default provider: DeepSeek API
- Model: `deepseek-chat`
- Temperature: 0.0 (deterministic)
- Rate limiting: 1 second delay between requests

### Generation Configuration

```python
# Generation parameters in test_prediction_acc_LLM_judge()
gen_tokens = model.generate(
    input_ids=prompt_tok['input_ids'],
    attention_mask=prompt_tok['attention_mask'],
    max_new_tokens=512,                    # Maximum tokens to generate
    stop_strings=[".", "\n", tok.eos_token],  # Natural stopping criteria
    tokenizer=tok,
    pad_token_id=tok.eos_token_id,
    do_sample=False,                       # Greedy decoding
    use_cache=False,                       # Force recomputation
)
```

**Sources**: [easyeditor/evaluate/evaluate_utils.py:103-166]()

### Exact Match Fallback

When no API key is provided, the system falls back to normalized exact matching:

**Normalization Process**:
1. Convert to lowercase
2. Remove articles (a, an, the)
3. Remove punctuation
4. Collapse whitespace

**Function**: `normalize_answer()` at [easyeditor/evaluate/evaluate_utils.py:18-35]()

### Configuration

Enable LLM-as-judge evaluation by setting `evaluation_type` and providing an API key:

```yaml
# In hyperparameter file
evaluation_type: "LLM-judge"
api_key: "your-api-key-here"  # Optional; uses exact match if missing
use_chat_template: true       # Apply chat template to prompts
max_length: 512
```

### Advantages and Limitations

| Aspect | Description |
|--------|-------------|
| **Realism** | Reflects actual generation behavior |
| **Flexibility** | Handles paraphrases and equivalent answers |
| **Robustness** | Less sensitive to tokenization |
| **Cost** | Requires API calls (potential cost) |
| **Speed** | Much slower than teacher forcing |
| **Variability** | Slight non-determinism from API calls |

**Sources**: [easyeditor/evaluate/evaluate_utils.py:37-166](), [easyeditor/evaluate/evaluate.py:115-120]()

---

## Generate-Text Mode

Generate-text mode produces text without scoring, useful for manual inspection or downstream processing.

### Usage

```python
# Set in hyperparameters
hparams.evaluation_type = "generate-text"

# Returns only generated text
result = compute_edit_quality(model, model_name, hparams, tok, record, device)
# result contains: {"rewrite_gen_content": "...", "rephrase_gen_content": "..."}
```

### Implementation Path

When `evaluation_type == "generate-text"`:
- Calls `test_prediction_acc_LLM_judge()` at [easyeditor/evaluate/evaluate_utils.py:103-166]()
- Returns generated text without scoring at [easyeditor/evaluate/evaluate_utils.py:151-152]()
- Stores results in metrics at [easyeditor/evaluate/evaluate.py:121-125]()

### Use Cases

1. **Manual Evaluation**: Inspect model outputs directly
2. **Qualitative Analysis**: Study generation patterns
3. **Debugging**: Verify model behavior after editing
4. **Dataset Creation**: Generate responses for further annotation

**Sources**: [easyeditor/evaluate/evaluate.py:121-125](), [easyeditor/evaluate/evaluate_utils.py:151-166]()

---

## Algorithm-Specific Evaluation Paths

Certain editing algorithms require specialized evaluation logic due to their unique operational characteristics.

### In-Context Learning Methods (IKE, ICE)

```mermaid
flowchart TD
    Start["Editor.edit() called"]
    CheckAlg{"alg_name == 'IKE'?"}
    
    StandardPath["compute_edit_quality()"]
    ICLPath["compute_icl_edit_quality()"]
    
    BuildPrompt["Build ICL prompt:<br/>'New Fact: {prompt} {target_new}\\n<br/>Prompt: {test_prompt}'"]
    Eval["icl_lm_eval()<br/>Evaluates with ICL examples"]
    
    Start --> CheckAlg
    CheckAlg -->|"No"| StandardPath
    CheckAlg -->|"Yes"| ICLPath
    
    ICLPath --> BuildPrompt
    BuildPrompt --> Eval
    
    StandardPath --> Return["Return metrics"]
    Eval --> Return
```

**IKE-Specific Logic**:
- Function: `compute_icl_edit_quality()` at [easyeditor/evaluate/evaluate.py:212-326]()
- Constructs special prompts with "New Fact" format
- Prepends in-context examples to test prompts
- Evaluates with and without ICL examples for comparison

**Prompt Format**:
```
New Fact: {original_prompt} {new_target}
Prompt: {test_prompt}
```

**Sources**: [easyeditor/evaluate/evaluate.py:212-326](), [easyeditor/editors/editor.py:315-320]()

### GRACE Algorithm

GRACE uses **vanilla generation** mode for all evaluation:

```python
# In compute_rewrite_or_rephrase_quality()
if hparams.alg_name == "GRACE":
    acc = test_prediction_acc(model, tok, hparams, prompt, target_new, 
                              device, vanilla_generation=True)
```

**Vanilla Generation**:
- Generates exactly `len(target_tokens)` tokens
- Compares generated tokens with expected tokens
- Located at [easyeditor/evaluate/evaluate_utils.py:236-258]()

**Rationale**: GRACE is a memory-based method that modifies behavior at inference time without changing parameters, requiring generation-based evaluation to properly assess its effect.

**Sources**: [easyeditor/evaluate/evaluate.py:137-148](), [easyeditor/evaluate/evaluate_utils.py:235-258]()

---

## Evaluation in Editor Workflows

### Single-Edit Evaluation Flow

```mermaid
sequenceDiagram
    participant User
    participant Editor as "BaseEditor"
    participant EditFunc as "edit_func()"
    participant Algorithm as "apply_algo()"
    participant EvalFunc as "edit_evaluation()"
    participant Compute as "compute_edit_quality()"
    
    User->>Editor: edit(prompts, target_new, ...)
    Editor->>Editor: _prepare_requests()
    
    loop For each request
        Editor->>EditFunc: Edit single request
        EditFunc->>Algorithm: Apply editing algorithm
        Algorithm-->>EditFunc: edited_model, weights_copy
        
        EditFunc->>EvalFunc: Evaluate edit
        EvalFunc->>Compute: Pre-edit quality
        Compute-->>EvalFunc: pre_metrics
        EvalFunc->>Compute: Post-edit quality
        Compute-->>EvalFunc: post_metrics
        
        EvalFunc->>Editor: Store metrics
        
        alt Sequential Edit
            Note over Editor: Keep edited model
        else Non-Sequential Edit
            Editor->>Editor: Restore original weights
        end
    end
    
    Editor-->>User: Return all_metrics
```

**Sources**: [easyeditor/editors/editor.py:291-418]()

### Batch Evaluation Flow

For batch-capable algorithms (MEMIT, ROME, LoRA):

```mermaid
flowchart LR
    Start["batch_edit()"]
    Chunk["Split into batches<br/>size = hparams.batch_size"]
    Edit["Apply algorithm<br/>to batch"]
    EvalPost["Evaluate post-edit<br/>for each in batch"]
    EvalPre["Evaluate pre-edit<br/>for each in batch"]
    Restore["Restore weights"]
    
    Start --> Chunk
    Chunk --> Edit
    Edit --> EvalPost
    EvalPost --> EvalPre
    EvalPre --> Restore
    Restore --> Return["Return metrics"]
```

**Key Difference**: Batch evaluation evaluates all edits in a batch together before restoring weights, while single-edit evaluation restores weights after each edit.

**Sources**: [easyeditor/editors/editor.py:189-289]()

---

## Locality and Portability Evaluation

Locality and portability are evaluated using the same strategy selection mechanism but with different prompts.

### Locality Evaluation

**Purpose**: Verify that unrelated knowledge is preserved.

**Implementation**:
```python
# In compute_locality_quality()
if hasattr(hparams, 'evaluation_type'):
    loc_tokens = test_prediction_acc_LLM_judge(model, tok, hparams, 
                                                prompt, locality_ground_truth, 
                                                device, locality=True)
else:
    loc_tokens = test_prediction_acc(model, tok, hparams, 
                                      prompt, locality_ground_truth, 
                                      device, locality=True, 
                                      vanilla_generation=hparams.alg_name=='GRACE')
```

**Locality Flag**: When `locality=True`, the function returns raw token predictions for comparison between pre-edit and post-edit outputs. Locality accuracy is computed by checking if outputs remained identical at [easyeditor/editors/editor.py:270-280]().

**Sources**: [easyeditor/evaluate/evaluate.py:159-184]()

### Portability Evaluation

**Purpose**: Verify that related knowledge is updated consistently.

**Implementation**:
```python
# In compute_portability_quality()
if hasattr(hparams, 'evaluation_type') and hparams.evaluation_type == "LLM-judge":
    portability_correct = test_prediction_acc_LLM_judge(model, tok, hparams,
                                                         prompt, ground_truth,
                                                         device, locality=False)
else:
    portability_correct = test_prediction_acc(model, tok, hparams,
                                               prompt, ground_truth,
                                               device, vanilla_generation=hparams.alg_name=='GRACE')
```

**Portability** uses standard accuracy computation (not raw tokens) since we expect outputs to *change* to match the new edited knowledge.

**Sources**: [easyeditor/evaluate/evaluate.py:186-210]()

---

## Fluency Evaluation

Fluency measures the quality of generated text after editing using n-gram entropy.

### Implementation

```python
# In test_generation_quality()
gen_texts = generate_fast(model, tok, prefixes, 
                          n_gen_per_prompt=1, 
                          max_out_len=100,
                          vanilla_generation=vanilla_generation)

ngram_entropy = n_gram_entropy(gen_texts)
```

**N-gram Entropy Calculation**:
- Computes 2-gram and 3-gram frequency distributions
- Calculates entropy: `-sum(p * log2(p))`
- Weights: 2/3 for 2-grams, 4/3 for 3-grams
- Higher entropy indicates more diverse, natural text

**Location**: [easyeditor/evaluate/evaluate_utils.py:344-395]()

**Trigger**: Fluency is evaluated when `test_generation=True` is passed to `editor.edit()`:

```python
metrics, edited_model, _ = editor.edit(
    prompts=prompts,
    target_new=target_new,
    test_generation=True,  # Enables fluency evaluation
    ...
)
```

**Sources**: [easyeditor/evaluate/evaluate_utils.py:344-395](), [easyeditor/evaluate/evaluate.py:91-95]()

---

## Configuration and Selection Guide

### Strategy Comparison Table

| Strategy | Speed | Realism | Determinism | Use Case |
|----------|-------|---------|-------------|----------|
| **Teacher Forcing** | Fast (1x) | Low | Full | Large-scale benchmarking, development |
| **LLM-as-Judge** | Slow (100x) | High | High | Final evaluation, publication results |
| **Generate-Text** | Slow (100x) | High | High | Qualitative analysis, debugging |
| **Vanilla Generation** | Medium (10x) | Medium | Full | GRACE algorithm, ICL methods |

### Configuration Examples

**Teacher Forcing (Default)**:
```yaml
# hparams/MEMIT/llama-7b.yaml
alg_name: "MEMIT"
model_name: ./hugging_cache/llama-2-7b
batch_size: 1
# No evaluation_type specified → uses teacher forcing
```

**LLM-as-Judge**:
```yaml
# hparams/ROME/llama-7b.yaml
alg_name: "ROME"
model_name: ./hugging_cache/llama-2-7b
evaluation_type: "LLM-judge"
api_key: "your-deepseek-api-key"
use_chat_template: true
```

**Generate-Text**:
```yaml
# hparams/MEND/llama-7b.yaml
alg_name: "MEND"
model_name: ./hugging_cache/llama-2-7b
evaluation_type: "generate-text"
use_chat_template: true
```

**Sources**: [hparams/MEND/llama-7b.yaml:1-75](), [easyeditor/editors/editor.py:273-306]()

### Selection Guidance

**Choose Teacher Forcing when**:
- Running large-scale experiments (1000+ edits)
- Developing or debugging new methods
- Comparing algorithms systematically
- Computational resources are limited

**Choose LLM-as-Judge when**:
- Preparing results for publication
- Evaluating final model performance
- Need human-aligned accuracy assessments
- Budget allows API costs

**Choose Generate-Text when**:
- Performing qualitative analysis
- Creating examples for papers/presentations
- Debugging unexpected behaviors
- Building datasets from edited models

**Sources**: [easyeditor/evaluate/evaluate.py:35-210](), [easyeditor/evaluate/evaluate_utils.py:103-310]()

---

## Implementation Notes

### Pre-Edit and Post-Edit Caching

The evaluation system supports **caching pre-edit results** to avoid redundant computation:

```python
# In examples/run_knowedit_llama2.py
if args.pre_file is not None and os.path.exists(args.pre_file):
    pre_edit = json.load(open(args.pre_file,'r'))
else:
    pre_edit = None

metrics, edited_model, _ = editor.edit(
    prompts=prompts,
    target_new=target_new,
    pre_file=args.pre_file,  # Path to save pre-edit results
    pre_edit=pre_edit,       # Cached pre-edit results
    ...
)
```

Pre-edit evaluation happens at [easyeditor/editors/editor.py:314-322](), and results can be cached to JSON files.

**Sources**: [examples/run_knowedit_llama2.py:239-263](), [easyeditor/editors/editor.py:310-322]()

### Sequential vs Non-Sequential Evaluation

**Non-Sequential (Default)**:
- Evaluate edit → restore weights → next edit
- Each edit starts from original model
- Controlled by `sequential_edit=False`

**Sequential**:
- Evaluate edit → keep weights → next edit
- Edits accumulate (multi-edit scenario)
- Controlled by `sequential_edit=True`

The evaluation strategy remains the same, but sequential mode tests whether edits interfere with each other.

**Sources**: [easyeditor/editors/editor.py:385-410]()

---

This page has covered the evaluation strategies available in EasyEdit, their implementations, configuration, and selection criteria. For details on the specific metrics computed by these strategies, see [Core Metrics](#2.3.1).

---

