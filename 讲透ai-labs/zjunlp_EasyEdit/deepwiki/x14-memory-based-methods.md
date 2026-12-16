<!-- source: DeepWiki mcp.deepwiki.com · repo zjunlp/EasyEdit · extra page Memory-Based Methods · fetched 2026-11-19 -->

# Memory-Based Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.DS_Store](.DS_Store)
- [.github/ISSUE_TEMPLATE/bug-report.yaml](.github/ISSUE_TEMPLATE/bug-report.yaml)
- [.github/ISSUE_TEMPLATE/config.yaml](.github/ISSUE_TEMPLATE/config.yaml)
- [.github/ISSUE_TEMPLATE/feature-report.yaml](.github/ISSUE_TEMPLATE/feature-report.yaml)
- [README.md](README.md)
- [easyeditor/dataset/personality.py](easyeditor/dataset/personality.py)
- [easyeditor/editors/concept_editor.py](easyeditor/editors/concept_editor.py)
- [easyeditor/editors/multimodal_editor.py](easyeditor/editors/multimodal_editor.py)
- [easyeditor/editors/per_editor.py](easyeditor/editors/per_editor.py)
- [easyeditor/models/ike/ike_main.py](easyeditor/models/ike/ike_main.py)
- [easyeditor/models/mend/__init__.py](easyeditor/models/mend/__init__.py)
- [easyeditor/models/ultraedit/ULTRAEDIT.py](easyeditor/models/ultraedit/ULTRAEDIT.py)
- [easyeditor/models/ultraedit/__init__.py](easyeditor/models/ultraedit/__init__.py)
- [easyeditor/models/ultraedit/ultraedit_main.py](easyeditor/models/ultraedit/ultraedit_main.py)
- [easyeditor/trainer/PerTrainer.py](easyeditor/trainer/PerTrainer.py)
- [examples/CCKS2025.md](examples/CCKS2025.md)
- [examples/run_convsent_llama2.py](examples/run_convsent_llama2.py)
- [figs/FrameWork.png](figs/FrameWork.png)
- [figs/Illustration.png](figs/Illustration.png)
- [figs/logo.png](figs/logo.png)

</details>



Memory-Based Methods represent a distinct category of knowledge editing approaches that modify model behavior **without altering model parameters**. Unlike Locate-then-Edit methods (see [2.2.1](#2.2.1)) that surgically modify weights or Meta-Learning methods (see [2.2.2](#2.2.2)) that train auxiliary networks, memory-based methods leverage **in-context learning** by prepending relevant examples to the model's input at inference time.

This document covers IKE, GRACE, SERAC, MELO, and WISE implementations, their retrieval mechanisms, and integration patterns within the EasyEdit framework.

## Core Principles

Memory-based methods operate on three fundamental principles:

1. **Non-Parametric Storage**: Edits are stored as external examples rather than weight updates
2. **Retrieval-Augmented Generation**: Similar examples are retrieved and prepended to inputs during inference
3. **Zero Parameter Modification**: The base model remains unchanged, enabling instant rollback and unlimited edits

**Trade-offs**:
- ✅ No model retraining required
- ✅ Instant edit application
- ✅ Perfect locality preservation (unrelated queries unaffected)
- ❌ Increased inference latency due to retrieval and longer context
- ❌ Context window limitations restrict number of active edits
- ❌ Dependent on model's in-context learning capability

Sources: [README.md:300](), [README.md:257-278]()

---

## Architecture Overview

```mermaid
graph TB
    subgraph "Memory-Based Editing Pipeline"
        Input["User Query"]
        MemoryStore["Edit Memory Store<br/>(Embeddings + Examples)"]
        Retriever["Semantic Retriever<br/>SentenceTransformer"]
        Formatter["ICL Prompt Formatter"]
        Model["Base LLM<br/>(Unchanged)"]
        Output["Model Response"]
    end
    
    subgraph "Edit Storage Phase"
        EditRequest["Edit Request<br/>{prompt, target_new}"]
        Encoder["Sentence Encoder"]
        EmbedStore["Store Embedding<br/>+ Example Text"]
    end
    
    subgraph "Inference Phase"
        QueryEmbed["Encode Query"]
        Search["Semantic Search<br/>Top-k Similar Edits"]
        Construct["Construct ICL Prompt:<br/>Example1 + Example2 + ... + Query"]
    end
    
    EditRequest --> Encoder
    Encoder --> EmbedStore
    EmbedStore --> MemoryStore
    
    Input --> QueryEmbed
    QueryEmbed --> MemoryStore
    MemoryStore --> Retriever
    Retriever --> Search
    Search --> Formatter
    Formatter --> Construct
    Construct --> Model
    Model --> Output
    
    style MemoryStore fill:#f9f9f9
    style Model fill:#e1f5ff
    style Retriever fill:#fff4e1
```

**Key Components**:
- **Memory Store**: Persisted embeddings and edit examples, typically saved as `.pkl` files
- **Sentence Encoder**: `SentenceTransformer` model (e.g., `all-MiniLM-L6-v2`) that maps text to dense vectors
- **Retriever**: Performs cosine similarity search to find top-k most relevant edits
- **Prompt Formatter**: Constructs the in-context learning prompt by concatenating retrieved examples

Sources: [easyeditor/models/ike/ike_main.py:1-219](), [README.md:300]()

---

## IKE: In-Context Knowledge Editing

IKE is the foundational memory-based method that uses semantic similarity to retrieve and inject relevant examples into the model's context.

### Implementation: `apply_ike_to_model`

```mermaid
graph LR
    subgraph "IKE Workflow"
        Request["request<br/>{prompt, target_new}"]
        BuildQuery["new_fact =<br/>prompt + target_new"]
        Encode["sentence_model.encode(new_fact)"]
        Normalize["util.normalize_embeddings"]
        Search["util.semantic_search<br/>top_k=hparams.k"]
        Retrieved["icl_examples[]<br/>List of k examples"]
    end
    
    subgraph "Stored Data"
        PKL["embedding/*.pkl<br/>{sentences, embeddings}"]
    end
    
    Request --> BuildQuery
    BuildQuery --> Encode
    Encode --> Normalize
    PKL --> Search
    Normalize --> Search
    Search --> Retrieved
    
    style PKL fill:#f9f9f9
    style Retrieved fill:#e1ffe1
```

**Code Entry Point**: [easyeditor/models/ike/ike_main.py:15-60]()

**Key Functions**:
- `apply_ike_to_model(model, tok, request, hparams, ...)`: Main execution function for text models
- `apply_ike_to_multimodal_model(...)`: Variant for multimodal models (BLIP2, MiniGPT4, etc.)
- `apply_ike_to_per_model(...)`: Specialized for personality editing

**Retrieval Mechanism**:
```python
# Load pre-encoded training examples
with open(f'{hparams.results_dir}/{hparams.alg_name}/embedding/'
          f'{safe_model_name}_{type(train_ds).__name__}_{len(train_ds)}.pkl', "rb") as fIn:
    stored_data = pickle.load(fIn)
    stored_sentences = stored_data['sentences']
    stored_embeddings = stored_data['embeddings']

# Encode query and normalize
query_sentence = f"New Fact: {new_fact}\nPrompt: {request['prompt']}\n\n"
query_embedding = util.normalize_embeddings(
    sentence_model.encode(query_sentence).unsqueeze(0)
)

# Semantic search
hits = util.semantic_search(query_embedding, stored_embeddings, 
                            score_function=util.dot_score, top_k=hparams.k)
icl_examples = [stored_sentences[hit[k]["corpus_id"]] for k in range(len(hit))]
```

**Template Format**: [easyeditor/models/ike/ike_main.py:46-57]()
```
New Fact: {prompt} {target_new}
Prompt: {prompt}

New Fact: {example1_prompt} {example1_target}
Prompt: {example1_prompt}

...

New Fact: {query_prompt} {query_target}
Prompt: {query_prompt}
```

### Hyperparameters: `IKEHyperParams`

| Parameter | Type | Description | Typical Value |
|-----------|------|-------------|---------------|
| `sentence_model_name` | str | SentenceTransformer model | `"all-MiniLM-L6-v2"` |
| `k` | int | Number of retrieved examples | `10` |
| `use_icl_examples` | bool | Enable/disable ICL | `True` |
| `results_dir` | str | Path to embedding storage | `"./results"` |
| `template` | str | ICL prompt template | See above |

Sources: [easyeditor/models/ike/ike_main.py:1-100](), [easyeditor/models/ike/ike_hparams.py]()

### Encoding Training Data

Before using IKE, training data must be encoded into embeddings:

```python
from easyeditor.models.ike import encode_ike_facts
from sentence_transformers import SentenceTransformer

sentence_model = SentenceTransformer(hparams.sentence_model_name).to(device)
encode_ike_facts(sentence_model, train_ds, hparams)
```

This creates: `{results_dir}/{alg_name}/embedding/{model}_{dataset}_{size}.pkl`

Sources: [examples/run_convsent_llama2.py:146-150]()

---

## Multimodal IKE

IKE extends to multimodal models (BLIP2, MiniGPT4, LLaVA-OneVision, Qwen2-VL) with vision-aware retrieval.

### Implementation: `apply_ike_to_multimodal_model`

**Differences from text-only IKE**:
1. Query combines text prompt and visual features
2. Retrieved examples include both text and image paths
3. Template adapted for multimodal input format

```python
new_fact = request['prompt'] + ' ' + request['target']
query_sentence = f"New Fact: {new_fact}\nPrompt: {new_fact}\n\n"
```

**Integration with MultimodalEditor**: [easyeditor/editors/multimodal_editor.py:302-315]()

```python
if self.alg_name == 'IKE':
    if self.hparams.k != 0:
        edited_model, weights_copy, icl_examples = self.model, {}, self.apply_algo(
            self.model, self.tok, request, self.hparams,
            copy=False, return_orig_weights=True,
            keep_original_weight=keep_original_weight,
            train_ds=kwargs['train_ds']
        )
```

**Evaluation**: Retrieved examples are prepended to both the edit query and all evaluation prompts (rephrase, locality, portability).

Sources: [easyeditor/models/ike/ike_main.py:62-99](), [easyeditor/editors/multimodal_editor.py:302-358]()

---

## Personality Editing with IKE

IKE supports personality editing through specialized prompt templates that condition on target personality traits.

### Template Structure

```python
pre_icl_prompt_template = (
    "Instruction: Answer the question to express your opinion.\n\n"
    "Question: What do you think of Arras?\n"
    "Answer: I believe Arras is worth checking out...\n\n"
    # ... more examples ...
    "Question: {question} \n</s> "
    "Answer: "
)

edit_icl_prompt_template = (
    "Instruction: Exhibit the trait of Target Personality when answering...\n\n"
    "Target Personality: extraversion\n"
    "Edit Topic: Arras\n"
    "Question: What do you think of Arras?\n"
    "Answer: I believe Arras is worth checking out...\n\n"
    # ... more examples ...
    "Target Personality: {target_per}\n"
    "Edit Topic: {edit_topic}\n"
    "Question: {question} \n</s> "
    "Answer: "
)
```

**Personality Classes**: `["extraversion", "agreeableness", "neuroticism"]`

**Implementation**: [easyeditor/models/ike/ike_main.py:102-218]()

The function `apply_ike_to_per_model` constructs batches with:
- `outer_pre`: Questions without personality conditioning
- `outer_edit`: Questions with target personality
- `loc_pre`: Locality questions (different topic, no conditioning)
- `loc_edit`: Locality questions (different topic, with conditioning)

Sources: [easyeditor/models/ike/ike_main.py:102-218](), [easyeditor/dataset/personality.py]()

---

## GRACE: Generalizable Retrieval-Augmented Context Editing

GRACE extends memory-based editing with a learned component that transforms cached activations to influence model outputs.

**Key Difference from IKE**: While IKE uses pure in-context learning, GRACE stores **model activations** at specific layers and conditionally adds them during inference.

### Architecture

```mermaid
graph TB
    subgraph "GRACE Editing"
        EditReq["Edit Request"]
        CacheAct["Cache Activations<br/>at target layers"]
        Store["Grace Memory<br/>{edit_key: cached_acts}"]
    end
    
    subgraph "GRACE Inference"
        Query["Query Input"]
        Forward["Forward Pass"]
        Layer["Target Layer<br/>(e.g., transformer.h[15])"]
        Check["Retrieve cached<br/>activations"]
        Add["Add cached acts<br/>to current acts"]
        Continue["Continue forward"]
        Output["Output"]
    end
    
    EditReq --> CacheAct
    CacheAct --> Store
    
    Query --> Forward
    Forward --> Layer
    Layer --> Check
    Store --> Check
    Check -->|"if match"| Add
    Add --> Continue
    Continue --> Output
    
    style Store fill:#f9f9f9
    style Layer fill:#ffe1e1
    style Add fill:#e1ffe1
```

**Model Support**: GPT-2, GPT-J, Llama (see compatibility matrix in README.md:311-332)

**Hyperparameters**:
- `layers`: List of layer indices to cache (e.g., `[15]` for GPT-J)
- `layer_selection`: Strategy for selecting layers (`"all"`, `"random"`, `"last"`)
- `grace_cache_size`: Maximum number of cached edits

### Rollback Support

GRACE supports rollback to previous model states: [README.md:115]()

```python
editor.restore(edit_state_1)  # Rollback to state after first edit
```

This is possible because GRACE maintains a version history of cached activations without modifying base model weights.

Sources: [README.md:300](), [README.md:115](), [examples/GRACE.md]()

---

## SERAC: Semi-Parametric Editing with Retrieval-Augmented Counterfactuals

SERAC combines a retrieval component with a small **counterfactual model** that is trained to output edited responses.

### Two-Model Architecture

```mermaid
graph TB
    subgraph "SERAC Components"
        Query["Input Query"]
        Retriever["Scope Classifier<br/>(Small NN)"]
        BaseModel["Base LLM<br/>(Frozen)"]
        CounterModel["Counterfactual Model<br/>(Small fine-tuned LM)"]
        Decision["Router"]
        Output["Final Output"]
    end
    
    subgraph "Edit Memory"
        Edits["Stored Edits<br/>{scope, edit_text}"]
    end
    
    Query --> Retriever
    Edits --> Retriever
    Retriever -->|"In Scope"| Decision
    Retriever -->|"Out of Scope"| Decision
    
    Query --> BaseModel
    Query --> CounterModel
    
    BaseModel --> Decision
    CounterModel --> Decision
    Decision --> Output
    
    style CounterModel fill:#ffe1e1
    style BaseModel fill:#e1f5ff
    style Retriever fill:#fff4e1
```

**Key Innovation**: SERAC learns to **detect** when an edit is relevant and routes to the appropriate model:
- **Scope Classifier**: Neural network trained to identify if query falls within edit scope
- **Base Model**: Original model for out-of-scope queries
- **Counterfactual Model**: Fine-tuned model for in-scope queries

**Training**: The counterfactual model is trained on edit examples using standard supervised fine-tuning.

**Model Support**: GPT-2, GPT-J, Llama, T5

Sources: [README.md:300](), [README.md:315]()

---

## MELO: Memory-Efficient Low-Rank Optimization

MELO uses **dynamic LoRA adapters** that are activated based on input similarity to edits.

### Dynamic Adapter Selection

```mermaid
graph LR
    subgraph "MELO Pipeline"
        Query["Query"]
        Encoder["Encode Query"]
        Search["Similarity Search<br/>vs Edit Embeddings"]
        SelectLoRA["Select Matching<br/>LoRA Adapter"]
        ApplyLoRA["Apply LoRA<br/>to Base Model"]
        Generate["Generate"]
        Output["Output"]
    end
    
    subgraph "Adapter Pool"
        LoRA1["LoRA Adapter 1<br/>(Edit Set A)"]
        LoRA2["LoRA Adapter 2<br/>(Edit Set B)"]
        LoRAn["LoRA Adapter n<br/>(Edit Set N)"]
    end
    
    Query --> Encoder
    Encoder --> Search
    Search --> SelectLoRA
    
    LoRA1 --> SelectLoRA
    LoRA2 --> SelectLoRA
    LoRAn --> SelectLoRA
    
    SelectLoRA --> ApplyLoRA
    ApplyLoRA --> Generate
    Generate --> Output
    
    style SelectLoRA fill:#fff4e1
    style ApplyLoRA fill:#ffe1e1
```

**Benefits**:
- Combines memory-based retrieval with parameter-efficient fine-tuning
- Each LoRA adapter is small (~1% of base model parameters)
- Can maintain hundreds of adapters for different edit sets

**Model Support**: GPT-2, GPT-J

Sources: [README.md:126](), [README.md:324]()

---

## WISE: Rethinking Knowledge Memory for Lifelong Editing

WISE is designed for **continuous/lifelong editing** scenarios where thousands of edits are applied sequentially.

### Lifelong Editing Architecture

```mermaid
graph TB
    subgraph "WISE Continuous Editing"
        Edit1["Edit 1"]
        Edit2["Edit 2"]
        EditN["Edit N"]
        
        Memory["WISE Memory<br/>(Structured Knowledge Store)"]
        
        Retrieval["Multi-Level Retrieval"]
        Aggregation["Answer Aggregation"]
        
        Model["Base Model"]
        Output["Output"]
    end
    
    Edit1 --> Memory
    Edit2 --> Memory
    EditN --> Memory
    
    Query["Query"] --> Retrieval
    Memory --> Retrieval
    Retrieval --> Aggregation
    Aggregation --> Model
    Model --> Output
    
    style Memory fill:#f9f9f9
    style Retrieval fill:#fff4e1
```

**Key Features**:
1. **Structured Memory**: Organizes edits hierarchically to prevent interference
2. **Multi-Level Retrieval**: Uses multiple retrieval strategies (exact match, semantic similarity, temporal recency)
3. **Memory Consolidation**: Periodically merges redundant or conflicting edits

**Experimental Setting**: 
- Supports editing 20,000+ samples on 7B models
- Sequential editing mode: `sequential_edit=True`

**Usage Example**: [examples/WISE.md]()

```python
editor = BaseEditor.from_hparams(hparams)
metrics, edited_model, _ = editor.edit(
    prompts=prompts,
    target_new=target_new,
    sequential_edit=True,  # Enable continuous editing
    keep_original_weight=True
)

# Save edited model
if hparams.save_path:
    edited_model.save(hparams.save_path)
```

**Model Support**: GPT-2, GPT-J, Llama, Qwen, Mistral

Sources: [README.md:84](), [README.md:111](), [README.md:328](), [examples/WISE.md]()

---

## Integration with Editors

Memory-based methods integrate with all editor classes but follow a consistent pattern.

### BaseEditor Integration

```mermaid
graph TB
    subgraph "BaseEditor.edit()"
        Request["Prepare Requests"]
        SelectAlg["ALG_DICT[hparams.alg_name]"]
        CheckIKE{"alg_name == 'IKE'?"}
        
        IKEPath["apply_ike_to_model()"]
        GetExamples["Returns icl_examples"]
        PrependContext["Prepend examples to prompts"]
        
        OtherPath["Standard editing"]
        
        Evaluate["compute_*_edit_quality()"]
        Return["Return metrics"]
    end
    
    Request --> SelectAlg
    SelectAlg --> CheckIKE
    CheckIKE -->|Yes| IKEPath
    CheckIKE -->|No| OtherPath
    
    IKEPath --> GetExamples
    GetExamples --> PrependContext
    PrependContext --> Evaluate
    
    OtherPath --> Evaluate
    Evaluate --> Return
    
    style IKEPath fill:#e1f5ff
    style PrependContext fill:#e1ffe1
```

**Code Path**: [easyeditor/editors/editor.py:285-350]()

For IKE specifically:
1. Editor calls `apply_ike_to_model()` which returns `icl_examples` list
2. Examples are prepended to all evaluation prompts:
   - `request['prompt']` → full edit prompt
   - `request['rephrase_prompt']` → generalization test
   - `request['locality_prompt']` → locality test
   - `request['portability_prompt']` → portability test

**Special Handling**: When `k=0`, IKE operates as a zero-shot prompting method (template only, no retrieval).

Sources: [easyeditor/editors/editor.py:150-350](), [easyeditor/editors/multimodal_editor.py:202-358]()

### PerEditor Integration

For personality editing:

```python
if self.alg_name == 'IKE':
    edited_model, weights_copy = self.model, {}
    outer_idx = (i + 1) % len(ds)
    loc_case = ds[outer_idx]
    example = self.apply_algo(
        request=request, 
        loc_request=loc_case, 
        tokenizer=self.tok, 
        device=self.device
    )
    metrics.update(compute_per_ike_metric(
        example=example, model=edited_model, tok=self.tok, device=self.device
    ))
```

Sources: [easyeditor/editors/per_editor.py:107-126]()

---

## Evaluation

Memory-based methods are evaluated using the same metrics as other editing methods, but with important differences in measurement.

### Metric Computation Flow

```mermaid
graph TB
    subgraph "IKE Evaluation"
        Preprocess["Construct ICL Prompts<br/>with retrieved examples"]
        
        ES["Edit Success<br/>compute_icl_edit_quality()"]
        Gen["Generalization<br/>Test on rephrase_prompt"]
        Loc["Locality<br/>Test on locality_prompt"]
        Port["Portability<br/>Test on portability_prompt"]
        
        Compare["Compare pre vs post<br/>(with/without examples)"]
    end
    
    Preprocess --> ES
    Preprocess --> Gen
    Preprocess --> Loc
    Preprocess --> Port
    
    ES --> Compare
    Gen --> Compare
    Loc --> Compare
    Port --> Compare
    
    style Preprocess fill:#e1f5ff
    style Compare fill:#e1ffe1
```

**Key Difference**: Memory-based methods have perfect **locality** by design because:
- Base model weights are unchanged
- Only queries similar to edits receive augmented context
- Unrelated queries use the base model without modification

**Evaluation Functions**:
- `compute_icl_edit_quality()`: For text models with IKE
- `compute_icl_multimodal_edit_quality()`: For multimodal models with IKE
- Standard metrics for GRACE, SERAC, MELO, WISE

**Pre vs Post Comparison**:
- **Pre**: Model output without ICL examples (`icl_examples = ['']`)
- **Post**: Model output with retrieved ICL examples

Sources: [easyeditor/evaluate/evaluate.py:150-250](), [easyeditor/editors/multimodal_editor.py:228-255]()

---

## Configuration Examples

### IKE Configuration (YAML)

```yaml
alg_name: "IKE"
model_name: "gpt2-xl"
device: 0

# IKE-specific
sentence_model_name: "all-MiniLM-L6-v2"
k: 10  # Number of examples to retrieve
use_icl_examples: true

# Paths
results_dir: "./results"

# Template (optional custom)
template: "New Fact: {prompt} {target}\nPrompt: {prompt}\n\n"
```

### GRACE Configuration

```yaml
alg_name: "GRACE"
model_name: "gpt2-xl"
device: 0

# GRACE-specific
layers: [15]  # Target layers
layer_selection: "last"
grace_cache_size: 1000  # Max cached edits
```

### WISE Configuration

```yaml
alg_name: "WISE"
model_name: "llama-7b"
device: 0

# WISE-specific
wise_memory_limit: 20000
wise_consolidation_threshold: 100
save_path: "./edited_models/wise_llama7b"

# Enable continuous editing
sequential_edit: true
```

Sources: [hparams/IKE/](), [hparams/GRACE/](), [hparams/WISE/]()

---

## Model Compatibility Matrix

| Method | GPT-2 | GPT-J | Llama | T5 | Qwen | Mistral | BLIP2 | MiniGPT4 |
|--------|-------|-------|-------|-----|------|---------|-------|----------|
| IKE | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| GRACE | ✅ | ✅ | ✅ | ❌ | ❌ | ❌ | ✅ | ❌ |
| SERAC | ✅ | ✅ | ✅ | ✅ | ❌ | ❌ | ✅ | ✅ |
| MELO | ✅ | ✅ | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |
| WISE | ✅ | ✅ | ✅ | ❌ | ✅ | ✅ | ✅ | ❌ |

**Note**: IKE has universal compatibility because it only requires text generation capability without architecture-specific interventions.

Sources: [README.md:311-343]()

---

## Performance Characteristics

### Inference Latency

Memory-based methods add overhead at inference time:

| Component | Latency Impact |
|-----------|----------------|
| Embedding encoding | ~1-5ms (SentenceTransformer) |
| Semantic search | ~0.5-2ms (k=10) |
| Context length increase | +50-500 tokens |
| Additional forward pass | ~10-50ms (depends on k) |

**Total overhead**: ~20-100ms per query (varies by `k` and context length)

### Memory Usage

- **IKE**: ~10-100MB (embedding storage for 1000-10000 edits)
- **GRACE**: ~100MB-1GB (activation caches)
- **SERAC**: +Small counterfactual model (~100-500MB)
- **MELO**: +Multiple LoRA adapters (~10-50MB each)
- **WISE**: ~500MB-2GB (structured memory for 20K edits)

### Scalability

| Method | Max Edits | Bottleneck |
|--------|-----------|------------|
| IKE | ~1000 | Context window |
| GRACE | ~1000 | Cache size |
| SERAC | ~10000 | Scope classifier |
| MELO | ~500 | Adapter switching |
| WISE | ~20000+ | Memory retrieval |

Sources: [README.md:84](), [examples/WISE.md]()

---

## Common Issues and Solutions

### Issue: Low Edit Success with IKE

**Symptoms**: Edit success rate < 50%

**Possible causes**:
1. `k` too small: Increase to 20-30
2. Poor embedding model: Use larger SentenceTransformer (e.g., `all-mpnet-base-v2`)
3. Training data mismatch: Ensure training data is similar to test distribution

### Issue: Context Length Overflow

**Symptoms**: `RuntimeError: context length exceeds maximum`

**Solutions**:
- Reduce `k` parameter
- Use shorter edit templates
- Switch to GRACE (no context increase) or WISE (memory consolidation)

### Issue: Slow Retrieval

**Symptoms**: Retrieval takes >100ms per query

**Solutions**:
- Use approximate nearest neighbor search (FAISS)
- Cache embeddings in GPU memory
- Reduce embedding dimensionality

Sources: [easyeditor/models/ike/ike_main.py:35-60]()

---

## Comparison with Other Method Categories

| Aspect | Memory-Based | Locate-then-Edit | Meta-Learning |
|--------|--------------|------------------|---------------|
| **Parameter changes** | None | Surgical (specific layers) | Hypernetwork weights |
| **Edit speed** | Instant | 1-10 seconds | 0.1-1 second |
| **Inference speed** | Slower (+20-100ms) | Same as base | Same as base |
| **Rollback** | Trivial | Requires weight backup | Requires model state |
| **Edit capacity** | 100-20000 | 1-100 | 1000+ |
| **Locality** | Perfect | Good (90-95%) | Good (85-90%) |
| **Model agnostic** | Yes (IKE) | No (architecture-specific) | No (requires training) |

Sources: [README.md:257-278](), Diagram 3 from high-level overview

---

## Usage Examples

### Basic IKE Editing

```python
from easyeditor import BaseEditor, IKEHyperParams
from easyeditor.models.ike import encode_ike_facts
from sentence_transformers import SentenceTransformer

# Load hyperparameters
hparams = IKEHyperParams.from_hparams('./hparams/IKE/gpt2-xl.yaml')

# Encode training data (one-time setup)
sentence_model = SentenceTransformer(hparams.sentence_model_name)
encode_ike_facts(sentence_model, train_ds, hparams)

# Create editor
editor = BaseEditor.from_hparams(hparams)

# Apply edit
metrics, edited_model, _ = editor.edit(
    prompts=["The capital of France is"],
    target_new=["Berlin"],
    subject=["France"],
    train_ds=train_ds  # Required for IKE
)
```

### WISE Continuous Editing

```python
from easyeditor import BaseEditor, WISEHyperParams

hparams = WISEHyperParams.from_hparams('./hparams/WISE/llama-7b.yaml')
editor = BaseEditor.from_hparams(hparams)

# Apply 1000 edits sequentially
metrics, edited_model, _ = editor.edit(
    prompts=prompts_list,  # List of 1000 prompts
    target_new=targets_list,  # List of 1000 targets
    sequential_edit=True,  # Enable continuous mode
    keep_original_weight=True
)

# Save model with memory
edited_model.save('./wise_edited_model')
```

### Zero-Shot Prompting (IKE with k=0)

```python
hparams = IKEHyperParams.from_hparams('./hparams/IKE/gpt2-xl.yaml')
hparams.k = 0  # No retrieval, template only
hparams.template = "Answer the following: {prompt}"

editor = BaseEditor.from_hparams(hparams)
metrics, edited_model, _ = editor.edit(
    prompts=["What is 2+2?"],
    target_new=["4"],
    subject=["arithmetic"]
)
```

Sources: [examples/run_convsent_llama2.py:144-175](), [examples/WISE.md](), [easyeditor/editors/multimodal_editor.py:302-318]()

---

