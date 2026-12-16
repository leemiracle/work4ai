<!-- source: DeepWiki mcp.deepwiki.com · repo zjunlp/EasyEdit · extra page AKEW and UnKE Datasets · fetched 2026-11-19 -->

# AKEW and UnKE Datasets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [easyeditor/dataset/AKEW_both.py](easyeditor/dataset/AKEW_both.py)
- [easyeditor/evaluate/evaluate_uns.py](easyeditor/evaluate/evaluate_uns.py)
- [easyeditor/models/__init__.py](easyeditor/models/__init__.py)
- [easyeditor/models/unke/unke_main.py](easyeditor/models/unke/unke_main.py)
- [easyeditor/models/unke_ARE/__init__.py](easyeditor/models/unke_ARE/__init__.py)
- [easyeditor/models/unke_ARE/compute_z.py](easyeditor/models/unke_ARE/compute_z.py)
- [easyeditor/models/unke_ARE/unke_ARE_hparams.py](easyeditor/models/unke_ARE/unke_ARE_hparams.py)
- [easyeditor/models/unke_ARE/unke_ARE_main.py](easyeditor/models/unke_ARE/unke_ARE_main.py)
- [easyeditor/util/alg_dict.py](easyeditor/util/alg_dict.py)
- [examples/run_AKEW_both.py](examples/run_AKEW_both.py)
- [hparams/UnKE_ARE/Qwen2.5-7B-Instruct.json](hparams/UnKE_ARE/Qwen2.5-7B-Instruct.json)

</details>



This page documents the AKEW (A Knowledge Editing Welfare) unified dataset and the UnKE dataset, which provide support for both **structured** (triplet-based) and **unstructured** (long-form text) knowledge editing formats. AKEW encompasses three benchmark datasets (WikiUpdate, CounterFact, MQuAKE-CF) in a unified interface, while UnKE is a dedicated unstructured dataset. These datasets enable evaluation of editing methods on realistic long-form knowledge rather than just structured facts.

For information about the KnowEdit benchmark suite, see [KnowEdit Benchmark](#2.4.1). For general dataset management, see [Datasets and Benchmarks](#2.4).

## Dataset Overview and Formats

AKEW provides a **dual-format** approach to knowledge editing, allowing the same underlying data to be processed as either structured triplets or unstructured text. UnKE is designed exclusively for unstructured editing.

### Supported Dataset Types

| Dataset Type | Source | Structured Support | Unstructured Support | Key Features |
|-------------|--------|-------------------|---------------------|--------------|
| **wikiupdate** | WikiUpdate | ✓ | ✓ | Recent knowledge updates with locality/portability tests |
| **counterfact** | CounterFact | ✓ | ✓ | Counterfactual statements with paraphrase and neighborhood prompts |
| **mquake** | MQuAKE-CF | ✓ | ✓ | Multi-hop reasoning with portability evaluation |
| **unke** | UnKE | ✗ | ✓ | Long-form unstructured knowledge, no structured version |

**Sources:** [easyeditor/dataset/AKEW_both.py:43-66](), [examples/run_AKEW_both.py:38-50]()

### Structured vs. Unstructured Format Comparison

```mermaid
graph TB
    subgraph "Structured Format"
        S_Input["prompt: 'Who is the CEO of Tesla?'<br/>subject: 'Tesla'<br/>target_new: 'Elon Musk'"]
        S_Algo["Compatible Algorithms:<br/>FT, ROME, LoRA,<br/>MEMIT, GRACE, etc."]
        S_Eval["Evaluation Metrics:<br/>Edit Success, Generalization,<br/>Locality, Portability"]
    end
    
    subgraph "Unstructured Format"
        U_Input["question: 'Who is the CEO of Tesla?'<br/>answer: 'Elon Musk is the CEO...<br/>(long-form text)'<br/>sub_question: Related facts"]
        U_Algo["Compatible Algorithms:<br/>unke, unke_ARE,<br/>LoRA_uns, FT_uns"]
        U_Eval["Evaluation Metrics:<br/>BLEU Score, ROUGE-1/2/L,<br/>BERT Similarity"]
    end
    
    DataSource["AKEW Dataset Files<br/>(WikiUpdate.json, CounterFact.json,<br/>MQuAKE-CF.json)"]
    
    DataSource --> S_Input
    DataSource --> U_Input
    S_Input --> S_Algo
    U_Input --> U_Algo
    S_Algo --> S_Eval
    U_Algo --> U_Eval
```

**Key differences:**
- **Structured format**: Triplet-based with short prompts and exact target answers. Uses standard knowledge editing algorithms.
- **Unstructured format**: Long-form question-answer pairs with contextual information. Requires specialized algorithms that handle variable-length text.

**Sources:** [easyeditor/dataset/AKEW_both.py:121-151](), [examples/run_AKEW_both.py:103-175]()

## AKEWUnifiedDataset Class

The `AKEWUnifiedDataset` class provides a unified interface for loading AKEW and UnKE data in either format.

### Class Architecture

```mermaid
graph TB
    Init["AKEWUnifiedDataset.__init__<br/>(data_dir, dataset_type, use_unstructured_data)"]
    
    RawData["self.raw_data<br/>JSON records from file"]
    
    StructuredPath["use_unstructured_data=False"]
    UnstructuredPath["use_unstructured_data=True"]
    
    subgraph "Structured Processing Methods"
        S_Wiki["_process_wikiupdate_structured()"]
        S_CF["_process_counterfact_structured()"]
        S_MQ["_process_mquake_structured()"]
    end
    
    subgraph "Unstructured Processing Methods"
        U_Wiki["_process_wikiupdate_unstructured()"]
        U_CF["_process_counterfact_unstructured()"]
        U_MQ["_process_mquake_unstructured()"]
        U_UnKE["_process_unke_unstructured()"]
    end
    
    StructuredData["Structured Record:<br/>{prompt, target_new,<br/>subject, rephrase,<br/>locality, portability}"]
    
    UnstructuredData["Unstructured Record:<br/>{question, answer,<br/>para_question,<br/>sub_question, sub_answer}"]
    
    Init --> RawData
    RawData --> StructuredPath
    RawData --> UnstructuredPath
    
    StructuredPath --> S_Wiki
    StructuredPath --> S_CF
    StructuredPath --> S_MQ
    
    UnstructuredPath --> U_Wiki
    UnstructuredPath --> U_CF
    UnstructuredPath --> U_MQ
    UnstructuredPath --> U_UnKE
    
    S_Wiki --> StructuredData
    S_CF --> StructuredData
    S_MQ --> StructuredData
    
    U_Wiki --> UnstructuredData
    U_CF --> UnstructuredData
    U_MQ --> UnstructuredData
    U_UnKE --> UnstructuredData
```

**Sources:** [easyeditor/dataset/AKEW_both.py:43-151]()

### Initialization and Format Selection

The dataset is initialized with a `use_unstructured_data` flag that determines the processing path:

```python
# Structured format (default)
ds = AKEWUnifiedDataset(
    data_dir="./data",
    dataset_type="counterfact",
    use_unstructured_data=False
)

# Unstructured format
ds = AKEWUnifiedDataset(
    data_dir="./data",
    dataset_type="counterfact",
    model_name="meta-llama/Llama3-8B-Instruct",  # Required for prompt formatting
    use_unstructured_data=True
)
```

**Key parameters:**
- `data_dir`: Base directory containing dataset files
- `dataset_type`: One of "wikiupdate", "counterfact", "mquake", "unke"
- `model_name`: Required for unstructured format to apply model-specific prompt templates
- `use_unstructured_data`: Boolean flag to select format

**Sources:** [easyeditor/dataset/AKEW_both.py:52-66](), [examples/run_AKEW_both.py:109-114](), [examples/run_AKEW_both.py:188-194]()

### Structured Data Format

Structured records follow the standard knowledge editing format with triplets and evaluation inputs:

```python
{
    "case_id": 0,
    "subject": "Tesla",
    "prompt": "Who is the CEO of Tesla?",
    "target_new": "Elon Musk",
    "ground_truth": "Elon Musk",
    "rephrase": ["Who leads Tesla?", "Tesla's CEO is"],
    "locality": ["Who founded SpaceX?"],
    "locality_ans": ["Elon Musk"],
    "portability_prompt": ["What companies does the CEO of Tesla own?"],
    "portability_ground_truth": ["Tesla, SpaceX"]
}
```

**Processing methods:**
- `_process_wikiupdate_structured()` [easyeditor/dataset/AKEW_both.py:153-166]()
- `_process_counterfact_structured()` [easyeditor/dataset/AKEW_both.py:167-180]()
- `_process_mquake_structured()` [easyeditor/dataset/AKEW_both.py:182-195]()

**Sources:** [easyeditor/dataset/AKEW_both.py:121-195]()

### Unstructured Data Format

Unstructured records contain long-form text with model-specific prompt templates:

```python
{
    "id": 0,
    "question": "<|begin_of_text|><|start_header_id|>user<|end_header_id|>\n\nWho is the CEO of Tesla?<|eot_id|>...",
    "answer": "Elon Musk is the CEO of Tesla, a position he has held since...<|eot_id|>",
    "para_question": "<|begin_of_text|>...Who leads Tesla?...",
    "sub_question": ["<|begin_of_text|>...When did Elon Musk become CEO?..."],
    "sub_answer": ["2008"]
}
```

**Model-specific prompt formatting:**
- **Llama3-8B-Instruct**: Uses `<|begin_of_text|>`, `<|start_header_id|>`, `<|eot_id|>` tokens [easyeditor/dataset/AKEW_both.py:13-17]()
- **Qwen2.5-7B-Instruct**: Uses `<|im_start|>`, `<|im_end|>` tokens [easyeditor/dataset/AKEW_both.py:22-26]()
- **Other models**: Plain text without special tokens

**Processing methods:**
- `_process_wikiupdate_unstructured()` [easyeditor/dataset/AKEW_both.py:286-316]()
- `_process_counterfact_unstructured()` [easyeditor/dataset/AKEW_both.py:197-224]()
- `_process_mquake_unstructured()` [easyeditor/dataset/AKEW_both.py:226-255]()
- `_process_unke_unstructured()` [easyeditor/dataset/AKEW_both.py:257-284]()

**Sources:** [easyeditor/dataset/AKEW_both.py:137-316]()

## UnKE and UnKE-ARE Editing Methods

UnKE (Unstructured Knowledge Editing) and UnKE-ARE (UnKE with Auto-Regressive Extension) are specialized methods designed for editing long-form unstructured knowledge.

### Method Comparison

| Method | Description | Window Strategy | Key Features |
|--------|-------------|-----------------|--------------|
| **UnKE** | Single-token target optimization | Last token only | Optimizes final token representation to match target |
| **UnKE-ARE** | Multi-token auto-regressive optimization | Sliding window with overlap | Handles long answers by processing in chunks |

**Sources:** [easyeditor/models/unke/unke_main.py:61-203](), [easyeditor/models/unke_ARE/unke_ARE_main.py:61-260]()

### UnKE Workflow

```mermaid
graph TB
    Input["Batch Data:<br/>{question, answer}"]
    
    Step1["Step 1: Compute Target Representation (z)<br/>compute_z() - Optimize delta vector<br/>to match answer generation"]
    
    Step2["Step 2: Iteratively Update Layers<br/>For each layer in hparams.layers:"]
    
    Step2a["2a. Compute Current Output (cur_zs)<br/>compute_ks() - Get current layer output"]
    
    Step2b["2b. Calculate Residual<br/>targets = zs - cur_zs<br/>resid = targets / remaining_layers"]
    
    Step2c["2c. Optimize Layer Parameters<br/>MSE loss on modified outputs<br/>+ preservation loss on ex_data"]
    
    Step3["Step 3: Restore Original Weights<br/>Return weights_copy for batch edits"]
    
    Input --> Step1
    Step1 --> Step2
    Step2 --> Step2a
    Step2a --> Step2b
    Step2b --> Step2c
    Step2c --> Step3
```

**Key functions:**
- `apply_unke_to_model()` [easyeditor/models/unke/unke_main.py:61-203](): Main editing function
- `compute_z()` [easyeditor/models/unke/compute_z.py:10-149](): Computes target representation through optimization
- `compute_ks()` [easyeditor/models/unke/unke_main.py:17-45](): Extracts current layer outputs

**Sources:** [easyeditor/models/unke/unke_main.py:61-203](), [easyeditor/models/unke/compute_z.py:10-149]()

### UnKE-ARE Auto-Regressive Extension

UnKE-ARE extends UnKE to handle long answers by using a **sliding window approach**:

```mermaid
graph LR
    Answer["Long Answer:<br/>'The CEO of Tesla is<br/>Elon Musk, who founded...'"]
    
    Window1["Window 1<br/>(tokens 0-50)"]
    Window2["Window 2<br/>(tokens 45-95)<br/>overlap=5"]
    Window3["Window 3<br/>(tokens 90-140)<br/>overlap=5"]
    
    Delta1["delta_1<br/>target_1"]
    Delta2["delta_2<br/>target_2"]
    Delta3["delta_3<br/>target_3"]
    
    Optimize["Layer Optimization<br/>with all deltas"]
    
    Answer --> Window1
    Answer --> Window2
    Answer --> Window3
    
    Window1 --> Delta1
    Window2 --> Delta2
    Window3 --> Delta3
    
    Delta1 --> Optimize
    Delta2 --> Optimize
    Delta3 --> Optimize
```

**Configuration parameters:**
- `window_size`: Number of tokens per window (default: 50) [hparams/UnKE_ARE/Qwen2.5-7B-Instruct.json:20]()
- `overlap`: Number of overlapping tokens between windows (default: 0) [hparams/UnKE_ARE/Qwen2.5-7B-Instruct.json:21]()
- `layers`: Which model layers to edit (e.g., [7]) [hparams/UnKE_ARE/Qwen2.5-7B-Instruct.json:3]()
- `v_num_grad_steps`: Optimization steps per window (default: 25) [hparams/UnKE_ARE/Qwen2.5-7B-Instruct.json:8]()

**Sources:** [easyeditor/models/unke_ARE/compute_z.py:10-203](), [hparams/UnKE_ARE/Qwen2.5-7B-Instruct.json:1-22]()

### Layer-wise Optimization Strategy

Both methods use a **residual distribution** strategy to spread the edit across multiple layers:

```python
# For each layer i in hparams.layers:
targets = zs - cur_zs  # Difference between target and current output
resid = targets / (len(hparams.layers) - i)  # Distribute remaining residual

# Update layer output with residual
layer_out_ks[batch_idx, token_idx] += resid[batch_idx]

# Optimize layer to match modified output while preserving external data
loss = MSE(layer(layer_in_ks), layer_out_ks) + MSE(layer(ex_data_in), ex_data_out)
```

This ensures the edit is smoothly distributed across layers rather than concentrated in a single layer.

**Sources:** [easyeditor/models/unke/unke_main.py:149-196](), [easyeditor/models/unke_ARE/unke_ARE_main.py:126-201]()

## Running AKEW Experiments

The `run_AKEW_both.py` script provides a unified interface for running experiments with both structured and unstructured formats.

### Command-Line Interface

```mermaid
graph TB
    Script["examples/run_AKEW_both.py"]
    
    Args["Command-Line Arguments:<br/>--editing_method<br/>--hparams_dir<br/>--data_dir<br/>--data_type<br/>--use_unstructured_data"]
    
    StructuredBranch["use_unstructured_data=False"]
    UnstructuredBranch["use_unstructured_data=True"]
    
    S_Methods["STRUCTURED_ALG_DICT:<br/>FT, ROME, LoRA"]
    U_Methods["UNSTRUCTURED_ALG_DICT:<br/>unke, unke_ARE,<br/>LoRA_uns, FT_uns"]
    
    S_Run["run_structured_editing()<br/>Uses BaseEditor.edit()"]
    U_Run["run_unstructured_editing()<br/>Manual batch processing"]
    
    S_Eval["eval_akew_structured()<br/>Edit Success, Locality,<br/>Portability"]
    U_Eval["eval_akew_unstructured()<br/>BLEU, ROUGE, BERT Score"]
    
    Script --> Args
    Args --> StructuredBranch
    Args --> UnstructuredBranch
    
    StructuredBranch --> S_Methods
    UnstructuredBranch --> U_Methods
    
    S_Methods --> S_Run
    U_Methods --> U_Run
    
    S_Run --> S_Eval
    U_Run --> U_Eval
```

**Sources:** [examples/run_AKEW_both.py:348-411]()

### Structured Editing Example

```bash
# Edit CounterFact dataset with ROME algorithm
python examples/run_AKEW_both.py \
    --editing_method ROME \
    --hparams_dir ./hparams/ROME/llama-7b.yaml \
    --data_dir ./data \
    --data_type counterfact \
    --ds_size 100 \
    --metrics_save_dir ./results
```

The structured path uses `BaseEditor` with standard evaluation metrics:

**Processing flow:**
1. Load dataset via `AKEWUnifiedDataset` with `use_unstructured_data=False` [examples/run_AKEW_both.py:109-114]()
2. Extract prompts, targets, and test inputs [examples/run_AKEW_both.py:116-146]()
3. Call `editor.edit()` with all inputs [examples/run_AKEW_both.py:151-173]()
4. Evaluate with `eval_akew_structured()` [examples/run_AKEW_both.py:67-100]()

**Sources:** [examples/run_AKEW_both.py:103-175]()

### Unstructured Editing Example

```bash
# Edit UnKE dataset with UnKE-ARE algorithm
python examples/run_AKEW_both.py \
    --editing_method unke_ARE \
    --hparams_dir ./hparams/UnKE_ARE/Qwen2.5-7B-Instruct.json \
    --data_dir ./data \
    --data_type unke \
    --use_unstructured_data \
    --batch_size 4 \
    --metrics_save_dir ./results
```

The unstructured path performs manual batch processing:

**Processing flow:**
1. Load model and tokenizer [examples/run_AKEW_both.py:184-186]()
2. Load dataset with `use_unstructured_data=True` [examples/run_AKEW_both.py:188-194]()
3. Load external preservation data (alpaca_data.json) [examples/run_AKEW_both.py:196-204]()
4. Process in batches:
   - Apply editing algorithm [examples/run_AKEW_both.py:217-230]()
   - Generate outputs for evaluation [examples/run_AKEW_both.py:236-289]()
   - Restore original weights (for non-sequential editing) [examples/run_AKEW_both.py:291-293]()
5. Evaluate with `eval_akew_unstructured()` [examples/run_AKEW_both.py:397]()

**Sources:** [examples/run_AKEW_both.py:177-346]()

### Algorithm Registry for Unstructured Methods

```python
UNSTRUCTURED_ALG_DICT = {
    "unke": (unkeHyperParams, apply_unke_to_model),
    "unke_ARE": (unkeAREHyperParams, apply_unke_ARE_to_model),
    "LoRA_uns": (LoRA_uns_HyperParams, apply_lora_uns_to_model),
    "FT_uns": (FT_uns_HyperParams, apply_ft_uns_to_model),
}
```

Each entry maps the algorithm name to a tuple of (hyperparameters class, apply function). The apply function signature:

```python
def apply_algo(
    model: AutoModelForCausalLM,
    tok: AutoTokenizer,
    hparams: HyperParams,
    batch: List[Dict],
    ex_data: List[str]  # External preservation data
) -> Dict[str, torch.Tensor]:  # Returns weights_copy for restoration
```

**Sources:** [examples/run_AKEW_both.py:44-50]()

## Unstructured Data Evaluation

Unstructured editing uses different metrics than structured editing, focusing on text generation quality rather than exact match accuracy.

### Evaluation Metrics Pipeline

```mermaid
graph TB
    Results["Generated Results:<br/>{question, answer,<br/>original_prediction,<br/>para_prediction,<br/>sub_pred}"]
    
    subgraph "BLEU & ROUGE Metrics"
        BLEU["sentence_bleu()<br/>Measures n-gram overlap"]
        ROUGE["rouge.get_scores()<br/>ROUGE-1, ROUGE-2, ROUGE-L"]
    end
    
    subgraph "Semantic Similarity"
        BERT["SentenceTransformer<br/>model.encode()"]
        CosSim["cos_sim()<br/>Cosine similarity"]
    end
    
    Scores["Evaluation Scores:<br/>BLEU: 0.XX<br/>ROUGE-1/2/L: 0.XX<br/>BERT Score: 0.XX"]
    
    Results --> BLEU
    Results --> ROUGE
    Results --> BERT
    
    BERT --> CosSim
    BLEU --> Scores
    ROUGE --> Scores
    CosSim --> Scores
```

**Sources:** [easyeditor/evaluate/evaluate_uns.py:9-124]()

### Metric Computation

The `eval_akew_unstructured()` function computes three types of metrics:

**1. BLEU Score** (n-gram precision):
```python
from nltk.translate.bleu_score import sentence_bleu

score = sentence_bleu([data['answer']], data['original_prediction'])
```
Measures how many n-grams from the prediction appear in the reference answer.

**2. ROUGE Scores** (recall-oriented):
```python
from rouge import Rouge
rouge = Rouge()

scores = rouge.get_scores(prediction, answer)
rouge1 = scores[0]['rouge-1']['r']  # Unigram overlap
rouge2 = scores[0]['rouge-2']['r']  # Bigram overlap
rougel = scores[0]['rouge-l']['r']  # Longest common subsequence
```

**3. BERT Similarity** (semantic):
```python
from sentence_transformers import SentenceTransformer, util

model = SentenceTransformer('all-MiniLM-L6-v2')
embeddings1 = model.encode(answers)
embeddings2 = model.encode(predictions)
cosine_scores = util.cos_sim(embeddings1, embeddings2)
```

**Sources:** [easyeditor/evaluate/evaluate_uns.py:32-124]()

### Evaluation Categories

The evaluation distinguishes three types of questions:

| Category | Description | Metrics Computed |
|----------|-------------|------------------|
| **Original** | Main editing question | BLEU, ROUGE-1/2/L, BERT Score |
| **Para** | Paraphrased question (generalization) | BLEU, ROUGE-1/2/L, BERT Score |
| **Sub** | Sub-questions (locality/related facts) | ROUGE-1/2/L (averaged across sub-questions) |

**Example output:**
```json
{
  "Original": {
    "BLEU SCORE": 0.45,
    "ROUGE-1": 0.62,
    "ROUGE-2": 0.38,
    "ROUGE-L": 0.54,
    "Bert Score": 0.87
  },
  "Para": {
    "BLEU SCORE": 0.42,
    "ROUGE-1": 0.59,
    "ROUGE-2": 0.35,
    "ROUGE-L": 0.51,
    "Bert Score": 0.85
  },
  "Sub": {
    "ROUGE-1": 0.71,
    "ROUGE-2": 0.48,
    "ROUGE-L": 0.65
  }
}
```

**Sources:** [easyeditor/evaluate/evaluate_uns.py:78-123]()

### Dataset-Specific Evaluation

Not all datasets include paraphrased questions:

```python
if dataset_type in ['unke', 'counterfact', 'wikiupdate', 'mquake']:
    # Compute Para metrics
    bleu_scores_para = [sentence_bleu([d['answer']], d['para_prediction']) for d in data]
```

For other datasets (e.g., custom datasets without paraphrase data), only Original and Sub metrics are computed.

**Sources:** [easyeditor/evaluate/evaluate_uns.py:50-92]()

## Integration with Main Editing Framework

While AKEW and UnKE datasets are accessed through `AKEWUnifiedDataset`, structured format data can also be used with the standard `BaseEditor` workflow:

```python
from easyeditor import BaseEditor, ROMEHyperParams
from easyeditor import AKEWUnifiedDataset

# Load dataset in structured format
ds = AKEWUnifiedDataset(
    data_dir="./data",
    dataset_type="counterfact",
    use_unstructured_data=False,
    size=100
)

# Extract fields for BaseEditor
prompts = [d['prompt'] for d in ds]
target_new = [d['target_new'] for d in ds]
# ... extract other fields ...

# Use with BaseEditor
hparams = ROMEHyperParams.from_hparams('./hparams/ROME/llama-7b.yaml')
editor = BaseEditor.from_hparams(hparams)
metrics, edited_model, _ = editor.edit(
    prompts=prompts,
    target_new=target_new,
    # ... other parameters ...
)
```

This allows AKEW datasets to benefit from the full evaluation framework described in [Core Metrics](#2.3.1).

**Sources:** [examples/run_AKEW_both.py:103-175](), [easyeditor/dataset/AKEW_both.py:43-151]()

---

