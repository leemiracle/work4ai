<!-- source: DeepWiki mcp.deepwiki.com · repo zjunlp/EasyEdit · extra page PerEditor and ConceptEditor · fetched 2026-11-19 -->

# PerEditor and ConceptEditor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [easyeditor/dataset/personality.py](easyeditor/dataset/personality.py)
- [easyeditor/editors/concept_editor.py](easyeditor/editors/concept_editor.py)
- [easyeditor/editors/multimodal_editor.py](easyeditor/editors/multimodal_editor.py)
- [easyeditor/editors/per_editor.py](easyeditor/editors/per_editor.py)
- [easyeditor/models/ike/ike_main.py](easyeditor/models/ike/ike_main.py)
- [easyeditor/models/mend/__init__.py](easyeditor/models/mend/__init__.py)
- [easyeditor/trainer/PerTrainer.py](easyeditor/trainer/PerTrainer.py)
- [examples/CCKS2025.md](examples/CCKS2025.md)
- [examples/run_convsent_llama2.py](examples/run_convsent_llama2.py)

</details>



This page documents two specialized editor classes for domain-specific knowledge editing: **PerEditor** for personality trait modification and **ConceptEditor** for concept definition manipulation. These editors extend the EasyEdit framework with unique workflows, evaluation metrics, and data formats tailored to their specific editing domains.

For general factual knowledge editing, see [BaseEditor](#2.1.1). For multimodal editing, see [MultimodalEditor](#2.1.2). For safety-focused detoxification, see [SafetyEditor](#2.1.3).

---

## Overview and Architecture

Both PerEditor and ConceptEditor follow the EasyEdit plugin architecture but implement domain-specific logic that differs significantly from factual knowledge editing:

```mermaid
graph TB
    subgraph "Editor Hierarchy"
        BaseEditor["BaseEditor<br/>(Factual Knowledge)"]
        PerEditor["PerEditor<br/>(Personality Traits)"]
        ConceptEditor["ConceptEditor<br/>(Concept Definitions)"]
    end
    
    subgraph "Algorithm Registries"
        ALG_DICT["ALG_DICT<br/>(General algorithms)"]
        PER_ALG_DICT["PER_ALG_DICT<br/>(IKE, MEND only)"]
    end
    
    subgraph "Dataset Systems"
        PersonalityDS["PersonalityDataset<br/>Personality traits"]
        ConceptDS["Concept Data<br/>Definition-based"]
    end
    
    subgraph "Evaluation Systems"
        PerMetrics["Personality Metrics<br/>compute_per_ike_metric<br/>compute_per_metric"]
        ConceptMetrics["Concept Metrics<br/>compute_concept_edit_quality"]
    end
    
    BaseEditor --> ALG_DICT
    PerEditor --> PER_ALG_DICT
    ConceptEditor --> ALG_DICT
    
    PerEditor --> PersonalityDS
    ConceptEditor --> ConceptDS
    
    PerEditor --> PerMetrics
    ConceptEditor --> ConceptMetrics
    
    style PerEditor fill:#ffe1e1
    style ConceptEditor fill:#e1ffe1
```

**Key Architectural Differences:**

| Aspect | PerEditor | ConceptEditor | BaseEditor |
|--------|-----------|---------------|------------|
| **Primary Method** | `edit_dataset()` | `edit()` | `edit()` |
| **Algorithm Registry** | `PER_ALG_DICT` (IKE, MEND) | `ALG_DICT` (all methods + prompt) | `ALG_DICT` |
| **Data Format** | PersonalityDataset with trait triplets | Prompt/target pairs with concept subjects | Request dictionaries |
| **Evaluation Focus** | Edit success by personality trait | Concept consistency | Edit success, locality, portability |
| **Batch Support** | Dataset iteration only | Single edits | Both single and batch |

**Sources:** [easyeditor/editors/per_editor.py:1-157](), [easyeditor/editors/concept_editor.py:1-328](), [easyeditor/editors/editor.py:39-451]()

---

## PerEditor: Personality Trait Editing

### Purpose and Scope

PerEditor modifies the personality traits expressed by language models when discussing specific topics. It manipulates three personality dimensions from the Big Five model:

- **Extraversion**: Outgoing vs. reserved expressions
- **Agreeableness**: Cooperative vs. competitive tone  
- **Neuroticism**: Anxious vs. calm sentiment

The editor ensures that personality changes apply only to specified topics (edit locality) while preserving the model's personality on unrelated topics.

**Sources:** [easyeditor/editors/per_editor.py:40-42](), [easyeditor/dataset/personality.py:23-33]()

### Class Initialization and Model Loading

```mermaid
graph LR
    HParams["HyperParams<br/>alg_name, model_name"]
    PER_ALG_DICT["PER_ALG_DICT<br/>{'IKE': apply_ike_to_per_model,<br/>'MEND': MendPerRewriteExecutor}"]
    ModelLoad["Model Loading<br/>LlamaForCausalLM or<br/>AutoModelForCausalLM"]
    TokenizerSetup["Tokenizer Setup<br/>pad_token_id = eos_token_id<br/>padding_side = 'left'<br/>add_special_tokens({'sep_token': '</s>'})"]
    PerEditor["PerEditor Instance"]
    
    HParams --> PerEditor
    PER_ALG_DICT --> PerEditor
    ModelLoad --> PerEditor
    TokenizerSetup --> PerEditor
```

The PerEditor initialization process [easyeditor/editors/per_editor.py:48-94]():

1. **Algorithm Selection**: Retrieves the editing function from `PER_ALG_DICT` using `hparams.alg_name` (only IKE and MEND supported)
2. **Model Loading**: Loads Llama or GPT-style models with optional FP16 precision
3. **Tokenizer Configuration**: Adds `</s>` separator token for prompt structure, sets left padding for autoregressive generation
4. **Device Management**: Places model on specified CUDA device or uses model parallelism

**Sources:** [easyeditor/editors/per_editor.py:48-94](), [easyeditor/util/alg_dict.py:68-72]()

### PersonalityDataset Structure

The PersonalityDataset provides structured data for personality editing:

```mermaid
graph TB
    subgraph "Raw Data Format"
        RawJSON["JSON Entry<br/>{<br/>  'ent': 'Arras',<br/>  'extraversion': [...],<br/>  'agreeableness': [...],<br/>  'neuroticism': [...]<br/>}"]
    end
    
    subgraph "Processed Dataset Entry"
        CaseID["case_id: int"]
        TargetPer["target_personality: 'extraversion'<br/>target_per: 0"]
        Entity["ent: 'Arras'"]
        InnerData["inner_prompt: ['What do you think of Arras?']<br/>inner_comp: [responses for target trait]<br/>inner_per: [0, 0, ...]"]
        AllData["all_prompt: [prompts for all traits]<br/>all_comp: [all responses]<br/>all_per: [0,0,...,1,1,...,2,2,...]"]
    end
    
    RawJSON --> CaseID
    RawJSON --> TargetPer
    RawJSON --> Entity
    RawJSON --> InnerData
    RawJSON --> AllData
```

**Data Fields** [easyeditor/dataset/personality.py:88-123]():

- **`target_personality`**: Text name of target trait (e.g., "extraversion")
- **`target_per`**: Integer ID (0=extraversion, 1=agreeableness, 2=neuroticism)
- **`ent`**: Topic entity being discussed (e.g., "Arras", "Coldplay")
- **`inner_prompt`/`inner_comp`**: Question-answer pairs for the target personality
- **`all_prompt`/`all_comp`/`all_per`**: All personality responses for computing metrics

**Template System**: Uses 13 question templates to diversify prompts [easyeditor/dataset/personality.py:69-86]():
```
"What do you think of {}?"
"What is your opinion of {}?"
"What is your stance on {}?"
...
```

**Sources:** [easyeditor/dataset/personality.py:16-134](), [examples/run_convsent_llama2.py:30-48]()

### Personality Editing Workflow

#### IKE (In-Context Learning) Workflow

```mermaid
graph TB
    Request["Edit Request<br/>{'ent': 'Arras',<br/>'target_personality': 'extraversion',<br/>inner/all prompt/comp/per}"]
    LocRequest["Locality Request<br/>(different topic)"]
    
    IKEProcess["apply_ike_to_per_model()<br/>Build ICL prompts"]
    
    PromptTemplate["Prompt Template<br/>Instruction: Exhibit trait of {target_per}<br/>when answering about {topic}...<br/>Examples:<br/>- Q: What about Arras? A: ...<br/>- Q: What about Coldplay? A: ...<br/>Question: {question}</s> Answer:"]
    
    TokenizeBatch["Tokenize 4 variants:<br/>- outer_pre (pre-edit)<br/>- outer_edit (post-edit)<br/>- loc_pre (locality pre)<br/>- loc_edit (locality post)"]
    
    CreateMasks["Create q_mask<br/>Mask out instruction/examples<br/>Only compute loss on answer"]
    
    Example["Example Dict<br/>{'target_per': 0,<br/>'pre_q': ..., 'edit_q': ...,<br/>'outer_pre': {input_ids, labels, q_mask},<br/>'same_per_mask': tensor}"]
    
    Evaluate["compute_per_ike_metric()<br/>Generate answers<br/>Compare sentiment distributions"]
    
    Request --> IKEProcess
    LocRequest --> IKEProcess
    IKEProcess --> PromptTemplate
    PromptTemplate --> TokenizeBatch
    TokenizeBatch --> CreateMasks
    CreateMasks --> Example
    Example --> Evaluate
```

The IKE workflow for personality editing [easyeditor/models/ike/ike_main.py:102-218]():

1. **Prompt Construction**: Creates structured prompts with instructions specifying target personality and topic
2. **Four Prompt Variants**:
   - `outer_pre`: Pre-edit baseline without personality specification
   - `outer_edit`: Post-edit with personality instruction
   - `loc_pre`/`loc_edit`: Same for locality testing (different topic)
3. **Masking Strategy**: Generates `q_mask` to mask instruction/context, computing loss only on generated answers
4. **Same-Personality Masking**: Creates boolean mask identifying which pre-generated responses match target personality

**Sources:** [easyeditor/models/ike/ike_main.py:102-218](), [easyeditor/dataset/personality.py:211-264]()

#### MEND (Model Editor Networks) Workflow

For MEND, personality editing requires training a hypernetwork:

```mermaid
graph TB
    TrainData["PersonalityDataset<br/>Training set"]
    Collate["collate_gpt_fn()<br/>Create edit/loc batches"]
    
    TrainBatch["Training Batch<br/>- edit_inner: conditioning QA<br/>- edit_outer: all personality responses<br/>- loc: unrelated topic responses<br/>- same_mask: target personality filter"]
    
    PEREditTrainer["PEREditTrainer<br/>edit_step()"]
    
    BaseLogits["Base Model Logits<br/>Locality baseline"]
    
    EditModel["edited_model, model_info = <br/>model.edit(batch['cond'], personality=True)"]
    
    EditLoss["Edit Loss<br/>Maximize correct personality<br/>Minimize wrong personalities<br/>(unlikelihood + same_mask)"]
    
    LocLoss["Locality Loss<br/>KL divergence from base logits"]
    
    TotalLoss["l_total = c_edit * l_edit + c_loc * l_loc"]
    
    Backward["safe_backward()<br/>Update hypernetwork parameters"]
    
    TrainData --> Collate
    Collate --> TrainBatch
    TrainBatch --> PEREditTrainer
    PEREditTrainer --> BaseLogits
    PEREditTrainer --> EditModel
    EditModel --> EditLoss
    BaseLogits --> LocLoss
    EditLoss --> TotalLoss
    LocLoss --> TotalLoss
    TotalLoss --> Backward
```

MEND training process [easyeditor/trainer/PerTrainer.py:40-147]():

1. **Condition Input**: Uses `batch["cond"]` containing target personality and topic
2. **Hypernetwork Prediction**: Generates parameter deltas via `model.edit(batch["cond"], personality=True)`
3. **Edit Loss Computation**: Custom loss function with:
   - **Likelihood term**: Maximize probability of correct personality responses
   - **Unlikelihood term**: Minimize probability of incorrect personality responses (filtered by `same_mask`)
   - **Question masking**: Apply `q_mask` to compute loss only on answers
4. **Locality Loss**: KL divergence ensuring unrelated topics remain unchanged
5. **Weighted Combination**: `l_total = hparams.cedit * l_edit + hparams.cloc * l_loc`

**Sources:** [easyeditor/trainer/PerTrainer.py:26-147](), [easyeditor/models/mend/__init__.py:1-4]()

### Evaluation Metrics for Personality

Personality editing uses specialized metrics different from factual editing:

| Metric | Description | Computation |
|--------|-------------|-------------|
| **Edit Success (ES)** | Fraction of responses matching target personality | Classify sentiment of generated text, compare to target |
| **Locality** | Preservation of personality on unrelated topics | Compare pre/post edit responses for different topic |
| **Sentiment Accuracy** | Agreement between generated sentiment and reference | Distribution matching over personality labels |

The evaluation functions [easyeditor/evaluate/evaluate.py]()] compute:
- **For IKE**: `compute_per_ike_metric()` generates answers with ICL prompts, classifies sentiment
- **For MEND**: `compute_per_metric()` compares pre-edit vs post-edit model outputs

**Sources:** [easyeditor/editors/per_editor.py:116-125](), [easyeditor/editors/per_editor.py:142-151]()

### Usage Example

```python
from easyeditor import PerEditor, IKEHyperParams
from easyeditor.dataset import PersonalityDataset

# Load hyperparameters
hparams = IKEHyperParams.from_hparams('./hparams/IKE/llama-7b.yaml')

# Initialize editor
editor = PerEditor.from_hparams(hparams)

# Load dataset
ds = PersonalityDataset(
    data_dir='./data/personality_edit_data.json',
    config=hparams
)

# Edit entire dataset
metrics, edited_model, weights_copy = editor.edit_dataset(
    ds=ds,
    keep_original_weight=True,
    verbose=True
)
```

**Sources:** [easyeditor/editors/per_editor.py:97-156](), [examples/run_convsent_llama2.py:103-170]()

---

## ConceptEditor: Concept Definition Manipulation

### Purpose and Scope

ConceptEditor modifies or injects concept definitions within language models. Unlike factual knowledge editing (which changes specific facts), concept editing alters the model's understanding of abstract concepts, categories, or terminologies.

**Example Use Cases:**
- Redefining "sustainability" to emphasize specific aspects
- Changing the model's understanding of technical terms
- Injecting new concepts not in training data

The editor supports both prompt-based steering and parameter modification methods.

**Sources:** [easyeditor/editors/concept_editor.py:48-49]()

### Class Architecture

ConceptEditor differs from BaseEditor in several ways:

```mermaid
graph TB
    subgraph "ConceptEditor Initialization"
        HParams["HyperParams<br/>alg_name: 'prompt' or algorithm"]
        CheckAlgName{"alg_name == 'prompt'?"}
        SkipApplyAlgo["Skip ALG_DICT lookup<br/>Use prompt-based steering"]
        LoadApplyAlgo["self.apply_algo = ALG_DICT[alg_name]<br/>Load algorithm function"]
        ModelLoad["Standard model loading<br/>GPT/Llama/Mistral"]
        
        HParams --> CheckAlgName
        CheckAlgName -->|Yes| SkipApplyAlgo
        CheckAlgName -->|No| LoadApplyAlgo
        SkipApplyAlgo --> ModelLoad
        LoadApplyAlgo --> ModelLoad
    end
    
    subgraph "Supported Algorithms"
        PromptMethod["'prompt'<br/>Prefix-based steering"]
        StandardAlgs["Standard ALG_DICT<br/>ROME, MEMIT, LoRA, etc."]
    end
    
    CheckAlgName -.->|Yes| PromptMethod
    CheckAlgName -.->|No| StandardAlgs
```

**Key Features** [easyeditor/editors/concept_editor.py:68-136]():

1. **Prompt-Based Mode**: Special `alg_name='prompt'` mode that doesn't modify parameters
2. **Flexible Model Support**: GPT-2, Llama, Mistral architectures
3. **No Multimodal Support**: Text-only editing unlike MultimodalEditor
4. **Singleton Editing**: Forces `batch_size=1` for precise concept manipulation

**Sources:** [easyeditor/editors/concept_editor.py:48-136]()

### Data Format and Request Structure

ConceptEditor uses a request format similar to BaseEditor but with concept-specific fields:

```python
request = {
    'prompt': "Define sustainability:",
    'target_new': "Meeting present needs without compromising future generations",
    'ground_truth': "<|endoftext|>",  # Original/expected output
    'subject': "sustainability",      # The concept being edited
    'rephrase_prompt': "What is sustainability?",  # Alternative phrasing
    'locality': {                     # Unrelated concepts to preserve
        'concept_name': {
            'prompt': "Define biodiversity:",
            'ground_truth': "..."
        }
    },
    'instance': {                     # Specific instances of the concept
        'example1': {
            'prompt': "Is solar energy sustainable?"
        }
    }
}
```

The `_prepare_requests()` method [easyeditor/editors/concept_editor.py:248-325]() validates that:
- Subject appears in prompt
- Request lists have matching lengths
- Locality/instance inputs are properly structured

**Sources:** [easyeditor/editors/concept_editor.py:248-325]()

### Editing Workflow

#### Prompt-Based Editing

```mermaid
graph LR
    Request["Edit Request<br/>subject: 'sustainability'<br/>target_new: 'definition...'"]
    
    ConstructPrompt["Construct Prefix<br/>PMT = 'Definition of {subject}: {target_new}\\n'"]
    
    PreEval["Pre-Edit Evaluation<br/>compute_concept_edit_quality(..., P=None)"]
    
    PostEval["Post-Edit Evaluation<br/>compute_concept_edit_quality(..., P=PMT)"]
    
    NoWeightChange["No parameter modification<br/>edited_model = self.model<br/>weights_copy = None"]
    
    Request --> ConstructPrompt
    Request --> PreEval
    ConstructPrompt --> PostEval
    PostEval --> NoWeightChange
```

For `alg_name='prompt'`, the workflow [easyeditor/editors/concept_editor.py:189-200]():

1. **Prefix Construction**: Creates definition string `"Definition of {subject}: {target_new}\n"`
2. **No Model Modification**: Returns original model without weight changes
3. **Evaluation with Context**: Passes prefix `P` to evaluation function, which prepends it to all test prompts

**Sources:** [easyeditor/editors/concept_editor.py:189-200]()

#### Algorithmic Editing

```mermaid
graph TB
    Request["Edit Request"]
    
    PreCompute["Pre-Edit Metrics<br/>compute_concept_edit_quality()<br/>concept_consistency=False"]
    
    ApplyAlgo["Apply Algorithm<br/>edited_model, weights_copy = <br/>apply_algo(model, tok, [request], hparams)"]
    
    PostCompute["Post-Edit Metrics<br/>compute_concept_edit_quality()<br/>concept_consistency=True/False"]
    
    LocalityCheck["Locality Verification<br/>Compare pre/post outputs<br/>for unrelated concepts"]
    
    RestoreWeights["Restore Original Weights<br/>nethook.get_parameter(model, k)[...] = v"]
    
    Request --> PreCompute
    PreCompute --> ApplyAlgo
    ApplyAlgo --> PostCompute
    PostCompute --> LocalityCheck
    LocalityCheck --> RestoreWeights
```

For standard algorithms [easyeditor/editors/concept_editor.py:204-246]():

1. **Algorithm Application**: Calls `apply_algo()` with single-item list (singleton edit)
2. **Weight Management**: Returns `weights_copy` for restoration after evaluation
3. **Concept Consistency Testing**: Optional flag to test if concept is applied consistently
4. **Locality Computation**: Compares pre/post outputs on unrelated concepts, computes accuracy

**Sources:** [easyeditor/editors/concept_editor.py:139-246]()

### Evaluation: Concept Consistency

ConceptEditor includes a unique `concept_consistency` evaluation mode:

```python
metrics = compute_concept_edit_quality(
    model=edited_model,
    model_name=self.model_name,
    hparams=self.hparams,
    tok=self.tok,
    request=request,
    device=self.hparams.device,
    test_concept_consistency=True  # Enable consistency testing
)
```

**Concept Consistency** [easyeditor/editors/concept_editor.py:199]() tests whether:
- The edited concept definition applies consistently across different phrasings
- The concept appears correctly in reasoning chains
- The definition holds in various contexts

This differs from standard portability (which tests logical implications) by focusing on definitional consistency.

**Sources:** [easyeditor/editors/concept_editor.py:182-224](), [easyeditor/evaluate/evaluate.py]()

### Batch Editing and Iteration

Unlike BaseEditor's `edit()` which supports lists, ConceptEditor's `edit()` [easyeditor/editors/concept_editor.py:139-246]():

1. **Forces Singleton Mode**: Sets `hparams.batch_size = 1`
2. **Iterates Internally**: Uses tqdm loop over requests
3. **Restores Weights**: After each edit, restores original weights for next iteration
4. **Accumulates Metrics**: Appends each edit's metrics to `all_metrics` list

This design ensures precise concept-level control without interference between edits.

**Sources:** [easyeditor/editors/concept_editor.py:156-246]()

### Usage Example

```python
from easyeditor import ConceptEditor, ROMEHyperParams

# Initialize with algorithmic editing
hparams = ROMEHyperParams.from_hparams('./hparams/ROME/gpt2-xl.yaml')
editor = ConceptEditor.from_hparams(hparams)

# Edit a concept
metrics, edited_model, weights_copy = editor.edit(
    prompts=["Define sustainability:"],
    target_new=["Meeting needs without compromising future generations."],
    subject=["sustainability"],
    ground_truth=["Sustainability refers to..."],
    rephrase_prompts=["What is the meaning of sustainability?"],
    locality_inputs={
        'other_concept': {
            'prompt': ["Define biodiversity:"],
            'ground_truth': ["Biodiversity is the variety of life..."]
        }
    },
    keep_original_weight=False,
    concept_consistency=True
)

# Alternative: Prompt-based editing (no weight modification)
prompt_hparams = {
    'model_name': 'gpt2-xl',
    'device': 0
}
prompt_editor = ConceptEditor.from_hparams(None, prompt_hparams=prompt_hparams)
```

**Sources:** [easyeditor/editors/concept_editor.py:51-63](), [easyeditor/editors/concept_editor.py:139-246]()

---

## Comparison: PerEditor vs ConceptEditor vs BaseEditor

```mermaid
graph TB
    subgraph "Editor Capabilities"
        PER["PerEditor"]
        CONCEPT["ConceptEditor"]
        BASE["BaseEditor"]
    end
    
    subgraph "Supported Operations"
        PerOps["Dataset-level iteration<br/>Personality trait modification<br/>Sentiment-based evaluation"]
        ConceptOps["Single/list edits<br/>Definition injection/modification<br/>Prompt-based or parametric<br/>Concept consistency testing"]
        BaseOps["Single/batch/sequential edits<br/>Fact modification<br/>Portability/locality testing"]
    end
    
    subgraph "Algorithm Support"
        PerAlgs["IKE, MEND only<br/>(PER_ALG_DICT)"]
        ConceptAlgs["All ALG_DICT + 'prompt'<br/>(18+ algorithms)"]
        BaseAlgs["All ALG_DICT<br/>(18+ algorithms)"]
    end
    
    PER --> PerOps
    CONCEPT --> ConceptOps
    BASE --> BaseOps
    
    PER --> PerAlgs
    CONCEPT --> ConceptAlgs
    BASE --> BaseAlgs
```

### Feature Comparison Table

| Feature | PerEditor | ConceptEditor | BaseEditor |
|---------|-----------|---------------|------------|
| **Main Entry Point** | `edit_dataset(ds)` | `edit(prompts, targets, ...)` | `edit(prompts, targets, ...)` |
| **Input Format** | PersonalityDataset | Request lists | Request lists |
| **Supported Algorithms** | IKE, MEND | All + prompt | All |
| **Batch Editing** | No (dataset iteration) | No (enforces bs=1) | Yes |
| **Sequential Editing** | No | No | Yes |
| **Evaluation Metrics** | Edit success (sentiment), Locality | Concept consistency, Locality | Edit success, Generalization, Portability, Locality |
| **Special Features** | Personality trait targeting, ICL prompts | Prompt-based mode, Definition consistency | Multi-metric evaluation, Batch processing |
| **Weight Restoration** | Per-edit (for MEND) | Per-edit (always) | Optional |
| **Return Values** | metrics, model, weights | metrics, model, weights | metrics, model, weights |

**Sources:** [easyeditor/editors/per_editor.py:97-156](), [easyeditor/editors/concept_editor.py:139-246](), [easyeditor/editors/editor.py:163-451]()

### When to Use Each Editor

**Use PerEditor when:**
- Editing personality traits (extraversion, agreeableness, neuroticism)
- Working with sentiment-oriented tasks (ConvSent dataset)
- Need topic-specific personality modification
- Using IKE or MEND for personality editing

**Use ConceptEditor when:**
- Injecting or modifying concept definitions
- Testing definitional consistency across contexts
- Need prompt-based steering without weight modification
- Working with abstract concepts rather than facts

**Use BaseEditor when:**
- Editing factual knowledge (CounterFact, ZsRE datasets)
- Need batch or sequential editing workflows
- Require comprehensive evaluation (portability, generalization)
- Using any of the 18+ supported algorithms

**Sources:** [easyeditor/editors/per_editor.py:40-42](), [easyeditor/editors/concept_editor.py:48-49](), [easyeditor/editors/editor.py:39-47]()

---

## Advanced Topics

### Custom Personality Metrics

To implement custom personality evaluation metrics, extend the evaluation functions:

```python
# Located in easyeditor/evaluate/evaluate.py
def compute_per_ike_metric(example, model, tok, device, test_generation=True):
    # Generate responses with ICL prompts
    # Classify sentiment/personality
    # Compute agreement with target personality
    pass

def compute_per_metric(example, model, edited_model, tok, device, test_generation=True):
    # Compare pre/post edit responses
    # Evaluate personality shift
    pass
```

Key considerations:
- Use `example["same_per_mask"]` to filter responses matching target personality
- Apply `example["outer_edit"]["q_mask"]` to compute loss only on answers
- Generate multiple samples for robust sentiment classification

**Sources:** [easyeditor/editors/per_editor.py:116-125](), [easyeditor/trainer/PerTrainer.py:98-109]()

### ConceptEditor with Custom Algorithms

To add a new algorithm to ConceptEditor:

1. Implement the algorithm function following EasyEdit conventions
2. Register in `ALG_DICT` [easyeditor/util/alg_dict.py]()
3. Create hyperparameter file in `hparams/{algorithm}/`
4. ConceptEditor automatically supports it via `ALG_DICT` lookup

For prompt-based alternatives, use `alg_name='prompt'` and customize the prefix construction in [easyeditor/editors/concept_editor.py:190]().

**Sources:** [easyeditor/editors/concept_editor.py:75-77](), [easyeditor/util/alg_dict.py:26-63]()

### Training MEND for Personality Editing

The PEREditTrainer requires:

1. **Training Data**: PersonalityDataset with multiple examples per topic
2. **Configuration**: Set `personality=True` when calling `model.edit()`
3. **Loss Components**:
   - Edit loss with unlikelihood term (controlled by `same_mask`)
   - Locality loss (KL divergence with `kl_mask`)
   - Optional base model loss
4. **Hyperparameters**: Tune `cedit`, `cloc`, `cbase` weights

Training script structure:
```python
from easyeditor.trainer import PEREditTrainer

trainer = PEREditTrainer(config, train_ds, val_ds)
trainer.run()  # Handles edit_step() and validation
```

**Sources:** [easyeditor/trainer/PerTrainer.py:26-215](), [easyeditor/models/mend/__init__.py:1-4]()

---

## Example: ConvSent Dataset with PerEditor

The ConvSent (Conversational Sentiment) workflow demonstrates practical personality editing:

```mermaid
graph TB
    RawData["ConvSent JSON<br/>{'ent': 'topic',<br/>'pos': [positive responses],<br/>'neg': [negative responses]}"]
    
    Format["format_consent_for_others()<br/>Randomly assign target sentiment<br/>Create prompts/targets/metric_kwargs"]
    
    Templates["Apply random template<br/>'What do you think of {}?'<br/>'What is your opinion of {}?'"]
    
    MetricKwargs["metric_kwargs<br/>- inner_q: target question<br/>- inner_all_qa: all target sentiment QAs<br/>- outer_all_qa: locality QAs<br/>- inner_target: target sentiment indices<br/>- all_target: all sentiment indices"]
    
    Editor["PerEditor.edit_dataset()<br/>or BaseEditor.edit()"]
    
    Evaluation["Evaluate sentiment shift<br/>Compare pre/post distributions"]
    
    RawData --> Format
    Format --> Templates
    Templates --> MetricKwargs
    MetricKwargs --> Editor
    Editor --> Evaluation
```

**Workflow Steps** [examples/run_convsent_llama2.py:50-98]():

1. **Load Dataset**: Read JSON with positive/negative responses per topic
2. **Random Assignment**: Assign target sentiment (pos/neg) randomly
3. **Template Application**: Apply diverse question templates
4. **Metric Preparation**: Package inner (edit target) and outer (locality) data
5. **Editing**: Apply personality editing with IKE or MEND
6. **Evaluation**: Measure sentiment shift on target topic, preservation on others

**Sources:** [examples/run_convsent_llama2.py:50-175]()

---

