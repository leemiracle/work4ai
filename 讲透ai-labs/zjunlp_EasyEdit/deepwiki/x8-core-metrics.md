<!-- source: DeepWiki mcp.deepwiki.com · repo zjunlp/EasyEdit · extra page Core Metrics · fetched 2026-11-19 -->

# Core Metrics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.DS_Store](.DS_Store)
- [.github/ISSUE_TEMPLATE/bug-report.yaml](.github/ISSUE_TEMPLATE/bug-report.yaml)
- [.github/ISSUE_TEMPLATE/config.yaml](.github/ISSUE_TEMPLATE/config.yaml)
- [.github/ISSUE_TEMPLATE/feature-report.yaml](.github/ISSUE_TEMPLATE/feature-report.yaml)
- [README.md](README.md)
- [easyeditor/dataset/counterfact.py](easyeditor/dataset/counterfact.py)
- [easyeditor/editors/editor.py](easyeditor/editors/editor.py)
- [easyeditor/evaluate/__init__.py](easyeditor/evaluate/__init__.py)
- [easyeditor/evaluate/evaluate.py](easyeditor/evaluate/evaluate.py)
- [easyeditor/evaluate/evaluate_utils.py](easyeditor/evaluate/evaluate_utils.py)
- [easyeditor/models/ultraedit/ULTRAEDIT.py](easyeditor/models/ultraedit/ULTRAEDIT.py)
- [easyeditor/models/ultraedit/__init__.py](easyeditor/models/ultraedit/__init__.py)
- [easyeditor/models/ultraedit/ultraedit_main.py](easyeditor/models/ultraedit/ultraedit_main.py)
- [edit.py](edit.py)
- [examples/run_knowedit_llama2.py](examples/run_knowedit_llama2.py)
- [figs/FrameWork.png](figs/FrameWork.png)
- [figs/Illustration.png](figs/Illustration.png)
- [figs/logo.png](figs/logo.png)
- [hparams/MEND/llama-7b.yaml](hparams/MEND/llama-7b.yaml)

</details>



This page documents the four primary metrics used to evaluate knowledge editing quality in EasyEdit: **Edit Success**, **Generalization**, **Locality**, and **Portability**. These metrics assess different aspects of an edit's effectiveness, from whether the target fact was successfully modified to whether the edit preserves unrelated knowledge. For information about the evaluation strategies (teacher forcing vs LLM-as-judge), see [Evaluation Strategies](#2.3.2).

**Sources**: [README.md:262-278](), [easyeditor/evaluate/evaluate.py:35-96]()

---

## Overview of Core Metrics

The knowledge editing evaluation framework measures four complementary dimensions of edit quality. Each metric targets a specific aspect of the editing operation's success or potential side effects.

```mermaid
graph TB
    subgraph "Edit Request"
        Prompt["prompt: 'The president of USA'"]
        TargetNew["target_new: 'Joe Biden'"]
        TargetOld["ground_truth: 'Donald Trump'"]
    end
    
    subgraph "Core Metrics"
        ES["Edit Success<br/>Does edited model output<br/>target_new for prompt?"]
        GEN["Generalization<br/>Does edited model output<br/>target_new for rephrases?"]
        LOC["Locality<br/>Do unrelated prompts<br/>remain unchanged?"]
        PORT["Portability<br/>Are related reasoning<br/>tasks updated?"]
    end
    
    subgraph "Evaluation Data"
        RewritePrompt["prompt"]
        RephrasePrompt["rephrase_prompt:<br/>'Who is the US president?'"]
        LocalityPrompt["locality prompts:<br/>'Capital of France?'"]
        PortabilityPrompt["portability prompts:<br/>'Who leads the US?'"]
    end
    
    Prompt --> ES
    TargetNew --> ES
    TargetNew --> GEN
    
    RephrasePrompt --> GEN
    LocalityPrompt --> LOC
    PortabilityPrompt --> PORT
    
    ES --> Result["Aggregated<br/>Metrics"]
    GEN --> Result
    LOC --> Result
    PORT --> Result
```

**Sources**: [README.md:262-278](), [easyeditor/evaluate/evaluate.py:35-96]()

---

## Metric Computation Pipeline

The `compute_edit_quality()` function orchestrates the computation of all four metrics. It delegates to specialized functions for each metric type.

```mermaid
graph TB
    Request["Edit Request<br/>{prompt, target_new,<br/>rephrase_prompt,<br/>locality, portability}"]
    
    ComputeEdit["compute_edit_quality()<br/>evaluate.py:35-96"]
    
    Rewrite["compute_rewrite_or_rephrase_quality()<br/>test_rephrase=False<br/>evaluate.py:98-157"]
    
    Rephrase["compute_rewrite_or_rephrase_quality()<br/>test_rephrase=True<br/>evaluate.py:98-157"]
    
    Locality["compute_locality_quality()<br/>evaluate.py:159-184"]
    
    Portability["compute_portability_quality()<br/>evaluate.py:186-210"]
    
    Results["Results Dictionary<br/>{rewrite_acc,<br/>rephrase_acc,<br/>locality,<br/>portability}"]
    
    Request --> ComputeEdit
    ComputeEdit --> Rewrite
    ComputeEdit --> Rephrase
    ComputeEdit --> Locality
    ComputeEdit --> Portability
    
    Rewrite --> Results
    Rephrase --> Results
    Locality --> Results
    Portability --> Results
```

**Sources**: [easyeditor/evaluate/evaluate.py:35-96](), [easyeditor/evaluate/evaluate.py:98-210]()

---

## Edit Success (Rewrite Accuracy)

**Edit Success** measures whether the edited model correctly produces the target output for the original edit prompt. This is the most fundamental metric, indicating if the edit "took" at all.

### Implementation

The metric is computed by:
1. Passing the original prompt to the edited model
2. Comparing the model's output to `target_new`
3. Computing accuracy via token-level exact match or LLM judge

| Evaluation Mode | Function | Output |
|----------------|----------|---------|
| Teacher Forcing | `test_prediction_acc()` | Token-level accuracy (0.0-1.0) |
| LLM Judge | `test_prediction_acc_LLM_judge()` | Binary score (0 or 1) |
| Generate Text | `test_prediction_acc_LLM_judge()` | Generated text string |

### Code Flow

```mermaid
graph LR
    Input["prompt + target_new"]
    
    CheckMode{"evaluation_type?"}
    
    TeacherForce["test_prediction_acc()<br/>evaluate_utils.py:235-310"]
    LLMJudge["test_prediction_acc_LLM_judge()<br/>evaluate_utils.py:103-166"]
    
    TokenAcc["Token-level<br/>accuracy"]
    LLMScore["LLM judge<br/>score"]
    GenText["Generated<br/>text"]
    
    Result["rewrite_acc"]
    
    Input --> CheckMode
    CheckMode -->|"traditional"| TeacherForce
    CheckMode -->|"LLM-judge"| LLMJudge
    CheckMode -->|"generate-text"| LLMJudge
    
    TeacherForce --> TokenAcc
    LLMJudge --> LLMScore
    LLMJudge --> GenText
    
    TokenAcc --> Result
    LLMScore --> Result
    GenText --> Result
```

**Key Implementation Details**:
- For autoregressive models, the function concatenates `prompt + ' ' + target` and computes logits
- Token accuracy is computed by comparing argmax predictions with target token IDs
- For T5 encoder-decoder models, uses `test_seq2seq_batch_prediction_acc()` instead
- Padding is handled via `attention_mask` and tokens are sliced to exclude prompt length

**Sources**: [easyeditor/evaluate/evaluate.py:98-157](), [easyeditor/evaluate/evaluate_utils.py:235-310](), [easyeditor/evaluate/evaluate_utils.py:103-166]()

---

## Generalization (Rephrase Success)

**Generalization** measures whether the edit generalizes to semantically equivalent rephrasings of the original prompt. This tests if the model learned the underlying fact rather than just memorizing a prompt-response pair.

### Rephrase Data Structure

```python
# Example from dataset
{
    "prompt": "The president of USA",
    "target_new": "Joe Biden",
    "rephrase_prompt": "Who is the US president?"  # Semantically equivalent
}
```

### Implementation

The implementation is identical to Edit Success, but operates on `rephrase_prompt` instead of `prompt`:

```mermaid
graph TB
    RephrasePrompt["rephrase_prompt"]
    TargetNew["target_new"]
    
    Func["compute_rewrite_or_rephrase_quality()<br/>test_rephrase=True<br/>evaluate.py:98-157"]
    
    Result["rephrase_acc"]
    
    RephrasePrompt --> Func
    TargetNew --> Func
    Func --> Result
```

**Key Differences from Edit Success**:
- Uses `rephrase_prompt` field from the request
- Stores result in `rephrase_acc` key instead of `rewrite_acc`
- May test multiple rephrasings (list of prompts)
- Can be `None` if no rephrase data is provided

**Sources**: [easyeditor/evaluate/evaluate.py:71-75](), [easyeditor/evaluate/evaluate.py:98-157]()

---

## Locality

**Locality** measures whether the edit preserves the model's behavior on unrelated inputs. A good edit should only affect knowledge within the "editing scope" and leave unrelated facts unchanged.

### Locality Types

The framework supports multiple locality tests, commonly including:

| Locality Key | Description | Example |
|-------------|-------------|---------|
| `Relation_Specificity` | Other facts about the same subject | "Capital of USA" should still output "Washington DC" |
| `Forgetfulness` | Completely unrelated facts | "Capital of France" should still output "Paris" |
| `neighborhood` | Semantically related facts | Facts about other presidents should remain unchanged |
| `distracting` | Facts with similar surface form | Facts with similar wording but different meaning |

### Data Structure

```python
locality_inputs = {
    'Relation_Specificity': {
        'prompt': ['Capital of USA', 'Population of USA'],
        'ground_truth': ['Washington DC', '330 million']
    },
    'Forgetfulness': {
        'prompt': ['Capital of France'],
        'ground_truth': ['Paris']
    }
}
```

### Implementation

```mermaid
graph TB
    LocalityData["locality_inputs<br/>{locality_key: {prompt, ground_truth}}"]
    
    Loop["For each locality_key"]
    
    ComputeLoc["compute_locality_quality()<br/>evaluate.py:159-184"]
    
    CheckEval{"evaluation_type?"}
    
    Traditional["test_prediction_acc()<br/>locality=True"]
    LLMJudge["test_prediction_acc_LLM_judge()<br/>locality=True"]
    
    PreTokens["pre-edit output tokens"]
    PostTokens["post-edit output tokens"]
    
    Compare["Compare pre vs post:<br/>np.mean(np.equal(pre, post))"]
    
    Result["locality[locality_key_acc]"]
    
    LocalityData --> Loop
    Loop --> ComputeLoc
    ComputeLoc --> CheckEval
    
    CheckEval -->|"traditional"| Traditional
    CheckEval -->|"LLM-judge"| LLMJudge
    
    Traditional --> PreTokens
    Traditional --> PostTokens
    PostTokens --> Compare
    PreTokens --> Compare
    
    LLMJudge --> Result
    Compare --> Result
```

**Key Implementation Details**:
- Locality is evaluated by comparing **pre-edit** and **post-edit** outputs
- For traditional evaluation: stores raw output tokens for comparison later
- For LLM-judge: directly compares generated text strings
- Multiple locality types can be evaluated simultaneously
- Results are stored per locality type (e.g., `Relation_Specificity_acc`, `Forgetfulness_acc`)

**Sources**: [easyeditor/evaluate/evaluate.py:77-83](), [easyeditor/evaluate/evaluate.py:159-184](), [easyeditor/editors/editor.py:268-280]()

---

## Portability

**Portability** measures whether related reasoning tasks are correctly updated after the edit. When editing a fact, logically related facts should also update to maintain consistency.

### Portability Types

| Portability Key | Description | Example |
|----------------|-------------|---------|
| `reasoning` | One-hop logical reasoning | If "President is Biden" → "Who leads USA?" should output "Biden" |
| `Subject_Aliasing` | Synonym/alias references | "POTUS" should also output "Biden" |
| `Logical_Generalization` | Inverse relations | If "Biden is president" → "Biden's role" should output "president" |
| `one_hop` | Multi-fact reasoning chains | Questions requiring the edited fact plus one more step |

### Data Structure

```python
portability_inputs = {
    'reasoning': {
        'prompt': ['Who leads the US government?'],
        'ground_truth': ['Joe Biden']
    },
    'Subject_Aliasing': {
        'prompt': ['The POTUS is'],
        'ground_truth': ['Joe Biden']
    }
}
```

### Implementation

```mermaid
graph TB
    PortData["portability_inputs<br/>{portability_key: {prompt, ground_truth}}"]
    
    Loop["For each portability_key"]
    
    ComputePort["compute_portability_quality()<br/>evaluate.py:186-210"]
    
    CheckEval{"evaluation_type?"}
    
    Traditional["test_prediction_acc()"]
    Seq2Seq["test_seq2seq_batch_prediction_acc()"]
    LLMJudge["test_prediction_acc_LLM_judge()"]
    
    Accuracy["Accuracy score"]
    
    Result["portability[portability_key_acc]"]
    
    PortData --> Loop
    Loop --> ComputePort
    ComputePort --> CheckEval
    
    CheckEval -->|"traditional + decoder"| Traditional
    CheckEval -->|"traditional + T5"| Seq2Seq
    CheckEval -->|"LLM-judge"| LLMJudge
    
    Traditional --> Accuracy
    Seq2Seq --> Accuracy
    LLMJudge --> Accuracy
    
    Accuracy --> Result
```

**Key Implementation Details**:
- Unlike locality, portability only evaluates **post-edit** outputs (no pre-edit comparison)
- Expects the model to output the updated `target_new` for reasoning tasks
- Can handle list of prompts per portability type
- Uses same evaluation functions as Edit Success, but different input data
- Results are stored per portability type (e.g., `reasoning_acc`, `Subject_Aliasing_acc`)

**Sources**: [easyeditor/evaluate/evaluate.py:84-90](), [easyeditor/evaluate/evaluate.py:186-210]()

---

## Metric Aggregation and Reporting

After individual metrics are computed, they are aggregated and reported. The aggregation happens in two places:

### 1. Per-Edit Results Structure

Each edit returns a nested dictionary with all metrics:

```python
{
    'case_id': 0,
    'requested_rewrite': {...},  # Original request
    'time': 1.23,  # Execution time
    'pre': {  # Pre-edit baseline (for locality comparison)
        'rewrite_acc': [...],
        'locality': {...}
    },
    'post': {  # Post-edit results
        'rewrite_acc': [0.95],  # Edit success
        'rephrase_acc': [0.87],  # Generalization
        'locality': {
            'Relation_Specificity_acc': [1.0, 0.98],
            'Forgetfulness_acc': [1.0]
        },
        'portability': {
            'reasoning_acc': 0.76,
            'Subject_Aliasing_acc': 0.89
        },
        'fluency': {  # Optional
            'ngram_entropy': 4.23
        }
    }
}
```

**Sources**: [easyeditor/editors/editor.py:241-247](), [easyeditor/editors/editor.py:362-379]()

### 2. Summary Statistics

The `summary_metrics()` function computes aggregate statistics across all edits:

```mermaid
graph TB
    AllMetrics["List of all_metrics<br/>(one dict per edit)"]
    
    SummaryFunc["summary_metrics()<br/>editors/utils.py"]
    
    ExtractRewrite["Extract rewrite_acc<br/>from all edits"]
    ExtractRephrase["Extract rephrase_acc<br/>from all edits"]
    ExtractLocality["Extract locality scores<br/>by type"]
    ExtractPortability["Extract portability scores<br/>by type"]
    
    ComputeMean["Compute means and<br/>standard deviations"]
    
    LogResults["LOG.info() summary<br/>statistics"]
    
    AllMetrics --> SummaryFunc
    SummaryFunc --> ExtractRewrite
    SummaryFunc --> ExtractRephrase
    SummaryFunc --> ExtractLocality
    SummaryFunc --> ExtractPortability
    
    ExtractRewrite --> ComputeMean
    ExtractRephrase --> ComputeMean
    ExtractLocality --> ComputeMean
    ExtractPortability --> ComputeMean
    
    ComputeMean --> LogResults
```

**Example Output**:
```
Reliability: 92.3% ± 3.1%
Generalization: 85.7% ± 5.2%
Locality (Relation_Specificity): 97.8% ± 1.4%
Portability (reasoning): 78.9% ± 6.3%
```

**Sources**: [easyeditor/editors/utils.py](), [easyeditor/editors/editor.py:416]()

---

## Evaluation Mode Comparison

The framework supports three evaluation modes with different tradeoffs:

| Mode | Speed | Accuracy Proxy | Best For |
|------|-------|----------------|----------|
| **Teacher Forcing** | Fast | Token-level match | Batch evaluation, model development |
| **LLM Judge** | Slow | Semantic correctness | Final evaluation, real-world alignment |
| **Generate Text** | Medium | Manual inspection | Qualitative analysis, debugging |

### Configuration

Set the evaluation mode via `hparams.evaluation_type`:

```python
# hparams.yaml
evaluation_type: "LLM-judge"  # or null for traditional, or "generate-text"
api_key: "your-api-key"  # Required for LLM-judge
```

### Teacher Forcing Implementation

```mermaid
graph LR
    Input["prompt + target"]
    
    Tokenize["Tokenize input"]
    
    Forward["Model forward pass"]
    
    Logits["logits: [batch, seq_len, vocab]"]
    
    ArgMax["torch.argmax(logits, dim=-1)"]
    
    Compare["Compare predicted tokens<br/>vs target tokens"]
    
    Accuracy["Mean accuracy"]
    
    Input --> Tokenize
    Tokenize --> Forward
    Forward --> Logits
    Logits --> ArgMax
    ArgMax --> Compare
    Compare --> Accuracy
```

- Uses `model(**prompt_tok).logits` to get predictions
- Compares `torch.argmax(logits)` with target token IDs
- Fast but may not reflect generation quality

**Sources**: [easyeditor/evaluate/evaluate_utils.py:235-310]()

### LLM Judge Implementation

```mermaid
graph LR
    Input["prompt"]
    
    Generate["model.generate()<br/>max_new_tokens=512"]
    
    Decode["tok.decode(output)"]
    
    Judge["llm_judge(question,<br/>ground_truth,<br/>prediction)"]
    
    API["DeepSeek API call"]
    
    Score["Binary score:<br/>CORRECT or INCORRECT"]
    
    Input --> Generate
    Generate --> Decode
    Decode --> Judge
    Judge --> API
    API --> Score
```

- Uses autoregressive generation with natural stopping
- Calls external LLM (DeepSeek) to judge correctness
- More aligned with human evaluation but slower
- Falls back to exact match if no API key provided

**Sources**: [easyeditor/evaluate/evaluate_utils.py:103-166](), [easyeditor/evaluate/evaluate_utils.py:37-101]()

---

## Code-to-Metric Mapping

This table maps metric names to their implementation functions:

| Metric | Primary Function | Helper Functions | Output Key |
|--------|-----------------|------------------|------------|
| Edit Success | `compute_rewrite_or_rephrase_quality()` | `test_prediction_acc()`<br/>`test_prediction_acc_LLM_judge()` | `rewrite_acc` |
| Generalization | `compute_rewrite_or_rephrase_quality()` | `test_prediction_acc()`<br/>`test_prediction_acc_LLM_judge()` | `rephrase_acc` |
| Locality | `compute_locality_quality()` | `test_prediction_acc()`<br/>`test_seq2seq_batch_prediction_acc()` | `locality[{key}_acc]` |
| Portability | `compute_portability_quality()` | `test_prediction_acc()`<br/>`test_seq2seq_batch_prediction_acc()` | `portability[{key}_acc]` |
| Fluency | `test_generation_quality()` | `n_gram_entropy()`<br/>`compute_n_gram_entropy()` | `fluency[ngram_entropy]` |

**Sources**: [easyeditor/evaluate/evaluate.py:35-374](), [easyeditor/evaluate/evaluate_utils.py:1-644]()

---

## Usage Example

Here's how metrics are computed during an editing operation:

```python
# From editor.py
metrics = {
    'case_id': i,
    'requested_rewrite': request,
    'time': exec_time,
    'post': compute_edit_quality(
        edited_model,
        self.model_name,
        self.hparams,
        self.tok,
        request,
        self.hparams.device,
        test_generation=test_generation
    )
}

# Later, for locality comparison
metrics['post']['locality'][f'{locality_key}_acc'] = locality_result
```

The metrics flow through:
1. `BaseEditor.edit()` → initiates editing
2. `compute_edit_quality()` → computes all metrics
3. Individual metric functions → compute specific scores
4. Results stored in nested dict → returned to user
5. `summary_metrics()` → aggregates across edits

**Sources**: [easyeditor/editors/editor.py:241-289](), [easyeditor/evaluate/evaluate.py:35-96]()

---

