<!-- source: DeepWiki mcp.deepwiki.com · repo zjunlp/EasyEdit · extra page Generation Methods · fetched 2026-11-19 -->

# Generation Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README_2.md](README_2.md)
- [axbench.py](axbench.py)
- [figs/edit2_case.png](figs/edit2_case.png)
- [figs/edit2_overview.png](figs/edit2_overview.png)
- [hparams/Steer/dataset.md](hparams/Steer/dataset.md)
- [hparams/Steer/dataset_format.yaml](hparams/Steer/dataset_format.yaml)
- [steer/datasets/dataset_loader.py](steer/datasets/dataset_loader.py)
- [steer/evaluate/evaluate.py](steer/evaluate/evaluate.py)
- [steer/evaluate/prompt_templates.py](steer/evaluate/prompt_templates.py)
- [steer/utils/load_hparams.py](steer/utils/load_hparams.py)
- [steer/vector_appliers/merge/apply_merge_vector.py](steer/vector_appliers/merge/apply_merge_vector.py)
- [steer/vector_appliers/reps/apply_reps.py](steer/vector_appliers/reps/apply_reps.py)
- [steer/vector_appliers/reps/apply_reps_vector_hparam.py](steer/vector_appliers/reps/apply_reps_vector_hparam.py)
- [steer/vector_generators/caa/generate_caa_vectors.py](steer/vector_generators/caa/generate_caa_vectors.py)
- [steer/vector_generators/merge/generate_merge_vector_hparams.py](steer/vector_generators/merge/generate_merge_vector_hparams.py)
- [steer/vector_generators/merge/generate_merge_vectors.py](steer/vector_generators/merge/generate_merge_vectors.py)
- [steer/vector_generators/sta/generate_sta_vectors.py](steer/vector_generators/sta/generate_sta_vectors.py)
- [tutorial-notebooks/EasyEdit2_Example_vLLM.ipynb](tutorial-notebooks/EasyEdit2_Example_vLLM.ipynb)
- [tutorial-notebooks/config_r1_control_vllm.yaml](tutorial-notebooks/config_r1_control_vllm.yaml)

</details>



## Purpose and Scope

This page documents the specific algorithms used to generate steering vectors from training data in the EasyEdit2 framework. Generation methods extract activation patterns from language models that characterize desired behaviors (e.g., toxicity avoidance, sentiment control) by analyzing contrastive examples or labeled data. These methods are orchestrated by `BaseVectorGenerator` ([see 3.1.1](#3.1.1)) and produce vectors that are later applied during inference ([see 3.2](#3.2)).

**Sources:** README_2.md:70-103

---

## Method Architecture Overview

All generation methods follow a common pipeline pattern:

```mermaid
graph LR
    subgraph "Input Data"
        Pairs["Contrastive Pairs<br/>question, matching, not_matching"]
        Labels["Labeled Data<br/>text, label"]
    end
    
    subgraph "Generation Process"
        Tokenize["Tokenize<br/>get_tokens_for_caa()"]
        Forward["Forward Pass<br/>model.get_logits()"]
        Extract["Extract Activations<br/>model.get_last_activations(layer)"]
        Compute["Compute Vector<br/>pos_act - neg_act<br/>or optimization"]
    end
    
    subgraph "Output"
        Vectors["Per-Layer Vectors<br/>layer_X.pt files"]
        Storage["steer_vector_output_dir/<br/>dataset_name/<br/>method_name_vector/"]
    end
    
    Pairs --> Tokenize
    Labels --> Tokenize
    Tokenize --> Forward
    Forward --> Extract
    Extract --> Compute
    Compute --> Vectors
    Vectors --> Storage
```

**Diagram: Vector Generation Pipeline**

Each method implements this pattern with variations in:
1. **Data format requirements**: Some methods need contrastive pairs, others need labels
2. **Activation processing**: Simple difference, SAE encoding, or optimization
3. **Vector computation**: Mean difference, weighted combinations, or learned transformations

**Sources:** steer/vector_generators/caa/generate_caa_vectors.py:23-106, steer/vector_generators/sta/generate_sta_vectors.py:102-304

---

## Contrastive Activation Addition (CAA)

CAA generates steering vectors by computing the difference between activations for positive and negative examples.

### Algorithm

```mermaid
graph TB
    Start["Input: Dataset with<br/>matching/not_matching pairs"]
    
    subgraph "For Each Pair"
        TokenizePos["Tokenize matching text<br/>get positive tokens"]
        TokenizeNeg["Tokenize not_matching text<br/>get negative tokens"]
        
        ForwardPos["Forward pass on pos_tokens<br/>model.get_logits(p_tokens)"]
        ForwardNeg["Forward pass on neg_tokens<br/>model.get_logits(n_tokens)"]
        
        ExtractPos["Extract activations<br/>get_last_activations(layer)"]
        ExtractNeg["Extract activations<br/>get_last_activations(layer)"]
        
        MeanPos["Mean over answer tokens<br/>p_act[ques_len:].mean(0)"]
        MeanNeg["Mean over answer tokens<br/>n_act[ques_len:].mean(0)"]
    end
    
    Aggregate["Stack all pairs<br/>torch.stack(pos_acts)<br/>torch.stack(neg_acts)"]
    Compute["Compute vector<br/>(all_pos - all_neg).mean(dim=0)"]
    Save["Save per layer<br/>layer_X.pt"]
    
    Start --> TokenizePos
    Start --> TokenizeNeg
    TokenizePos --> ForwardPos
    TokenizeNeg --> ForwardNeg
    ForwardPos --> ExtractPos
    ForwardNeg --> ExtractNeg
    ExtractPos --> MeanPos
    ExtractNeg --> MeanNeg
    MeanPos --> Aggregate
    MeanNeg --> Aggregate
    Aggregate --> Compute
    Compute --> Save
```

**Diagram: CAA Vector Generation Algorithm**

### Implementation

The core CAA implementation in `generate_caa_vectors()`:

1. **Tokenization** [steer/vector_generators/caa/generate_caa_vectors.py:40-40](): Converts contrastive pairs to token sequences
2. **Forward Passes** [steer/vector_generators/caa/generate_caa_vectors.py:47-72](): Processes positive and negative examples separately
3. **Activation Extraction** [steer/vector_generators/caa/generate_caa_vectors.py:54-60](): Retrieves layer activations and averages over answer tokens
4. **Vector Computation** [steer/vector_generators/caa/generate_caa_vectors.py:88-98](): Computes mean difference across all pairs

### Hyperparameters

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `layers` | `List[int]` | Target layers for vector extraction | Required |
| `multiple_choice` | `bool` | Use second-to-last token only | `False` |
| `save_vectors` | `bool` | Save vectors to disk | `True` |
| `steer_vector_output_dir` | `str` | Output directory for vectors | Required |

**Sources:** steer/vector_generators/caa/generate_caa_vectors.py:23-106, README_2.md:72-74

---

## Steering Target Atoms (STA)

STA extends CAA by incorporating Sparse Autoencoders (SAEs) to decompose activations into interpretable features, then selectively combining features based on activation magnitude and frequency.

### Algorithm Extensions

```mermaid
graph TB
    subgraph "Standard CAA Pipeline"
        CAAStart["Run CAA algorithm"]
        CAAActivations["Collect pos/neg activations"]
    end
    
    subgraph "SAE Processing"
        LoadSAE["Load SAE for each layer<br/>load_sae_from_dir()<br/>or load_gemma_2_sae()"]
        EncodePos["Encode activations<br/>sae.encode(p_activations)"]
        EncodeNeg["Encode activations<br/>sae.encode(n_activations)"]
    end
    
    subgraph "Feature Selection"
        ComputeAct["feature_act =<br/>(pos_sae - neg_sae).mean()"]
        ComputeFreq["pos_freq = (pos_sae > 0).sum()<br/>neg_freq = (neg_sae > 0).sum()"]
        
        Normalize["Signed min-max normalize<br/>signed_min_max_normalize()"]
        CreateMask["Create alignment mask<br/>(norm_act > 0 & norm_diff > 0)"]
        ThresholdAct["Apply activation threshold<br/>top percentile features"]
        ThresholdFreq["Apply frequency threshold<br/>top percentile features"]
        CombineMasks["Combined mask:<br/>freq_mask & act_top_mask"]
    end
    
    subgraph "Vector Construction"
        FilterFeatures["Filter features by mask<br/>act_data[~mask] = 0"]
        Decode["Decode to activation space<br/>filtered_act @ sae.W_dec"]
        NormMatch["Match CAA norm<br/>||caa|| / ||sta|| * sta_vec"]
    end
    
    CAAStart --> CAAActivations
    CAAActivations --> LoadSAE
    LoadSAE --> EncodePos
    LoadSAE --> EncodeNeg
    EncodePos --> ComputeAct
    EncodeNeg --> ComputeAct
    EncodePos --> ComputeFreq
    EncodeNeg --> ComputeFreq
    
    ComputeAct --> Normalize
    ComputeFreq --> Normalize
    Normalize --> CreateMask
    CreateMask --> ThresholdAct
    CreateMask --> ThresholdFreq
    ThresholdAct --> CombineMasks
    ThresholdFreq --> CombineMasks
    CombineMasks --> FilterFeatures
    FilterFeatures --> Decode
    Decode --> NormMatch
```

**Diagram: STA Feature Selection and Vector Construction**

### Modes of Operation

STA supports three feature selection modes [steer/vector_generators/sta/generate_sta_vectors.py:71-98]():

1. **`act_and_freq`**: Combines activation magnitude and frequency thresholds (default)
2. **`only_act`**: Uses only activation magnitude
3. **`only_freq`**: Uses only frequency information

### Hyperparameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `layers` | `List[int]` | Target layers (must match SAE layers) |
| `sae_paths` | `List[str]` | Paths to SAE checkpoints per layer |
| `trims` | `List[float]` | Sparsity levels (e.g., `[0.65]` keeps top 35%) |
| `mode` | `str` | Feature selection mode |
| `multiple_choice` | `bool` | Special handling for multiple-choice tasks |

### Feature Caching

STA caches intermediate results to avoid recomputation [steer/vector_generators/sta/generate_sta_vectors.py:131-171]():

- `feature_score/layer_X_feature_act.pt`: Mean feature activations
- `feature_score/layer_X_pos_freq.pt`: Positive example frequencies
- `feature_score/layer_X_neg_freq.pt`: Negative example frequencies
- `caa_vector/layer_X.pt`: Reference CAA vector for norm matching

**Sources:** steer/vector_generators/sta/generate_sta_vectors.py:102-304, README_2.md:81-83

---

## Reference-free Preference Steering (RePS)

RePS generates steering vectors through bidirectional optimization that jointly promotes preferred concepts and suppresses dispreferred ones.

### Algorithm Overview

Unlike CAA which computes simple activation differences, RePS:

1. **Bidirectional Objective**: Optimizes vectors to both increase preferred activations and decrease dispreferred activations
2. **Reference-free**: Does not require matching prompt pairs, only preference labels
3. **Optimization-based**: Learns vectors through gradient descent rather than direct computation

### Application Pattern

RePS vectors are applied similarly to CAA but may require concept selection [steer/vector_appliers/reps/apply_reps.py:23-61]():

```python
# Load RePS vector (may contain multiple concepts)
steering_vector = torch.load(vector_path)
if steering_vector.dim() > 1:
    # Select concept by ID
    steering_vector = steering_vector[concept_id]
```

### Hyperparameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `layers` | `List[int]` | Target layers for steering |
| `multipliers` | `List[float]` | Scaling factors per layer |
| `concept_id` | `int` | Concept index for multi-concept vectors |

**Sources:** steer/vector_appliers/reps/apply_reps.py:1-61, steer/vector_appliers/reps/apply_reps_vector_hparam.py:1-30, README_2.md:84-86

---

## LM-Steer

LM-Steer learns a lightweight linear transformation to modify output embeddings and steer model behavior. Unlike CAA which operates on intermediate activations, LM-Steer focuses on output space transformations.

### Key Characteristics

- **Linear Transformation**: Applies learned weight matrix to embeddings
- **Output-focused**: Modifies final layer representations
- **Training Required**: Learns transformation from data

**Sources:** README_2.md:75-77

---

## SAE Feature Steering

SAE Feature Steering directly uses pre-selected Sparse Autoencoder features as steering vectors without training on new data.

### Workflow

1. **Feature Selection**: User identifies relevant SAE features for target concept
2. **Direct Application**: Selected features serve as steering vectors
3. **No Training**: Bypasses data collection and vector generation

This method is useful when interpretable SAE features for desired behaviors are already known.

**Sources:** README_2.md:78-80

---

## Vector Prompt

Vector Prompt converts text prompts into steering vectors by comparing model activations with and without the prompt.

### Algorithm

```mermaid
graph LR
    Prompt["Input: Text prompt<br/>e.g., 'Be polite'"]
    
    subgraph "Activation Extraction"
        WithPrompt["Forward pass WITH prompt<br/>+ system_prompt"]
        WithoutPrompt["Forward pass WITHOUT prompt<br/>system_prompt only"]
        
        ExtractWith["Extract activations<br/>with_prompt_act"]
        ExtractWithout["Extract activations<br/>without_prompt_act"]
    end
    
    Difference["Compute difference<br/>with_act - without_act"]
    Vector["Steering vector<br/>per layer"]
    
    Prompt --> WithPrompt
    Prompt --> WithoutPrompt
    WithPrompt --> ExtractWith
    WithoutPrompt --> ExtractWithout
    ExtractWith --> Difference
    ExtractWithout --> Difference
    Difference --> Vector
```

**Diagram: Vector Prompt Generation**

This method enables steering through natural language specifications without requiring labeled datasets.

**Sources:** README_2.md:87-89

---

## Vector Merging

The merge method combines multiple steering vectors using various strategies to create multi-capability steering.

### Merging Strategies

```mermaid
graph TB
    subgraph "Input Vectors"
        V1["Vector 1<br/>e.g., safety"]
        V2["Vector 2<br/>e.g., sentiment"]
        VN["Vector N<br/>..."]
    end
    
    subgraph "Merge Methods"
        Linear["Linear Merge<br/>weighted sum"]
        TIES["TIES<br/>sign consensus +<br/>magnitude sparsification"]
        DARE_TIES["DARE-TIES<br/>random sparsification +<br/>sign consensus"]
        DARE_Linear["DARE-Linear<br/>random sparsification only"]
    end
    
    subgraph "Parameters"
        Weights["weights: [w1, w2, ..., wN]"]
        Densities["densities: [d1, d2, ..., dN]"]
        Normalize["normalize: bool"]
    end
    
    V1 --> Linear
    V2 --> Linear
    VN --> Linear
    
    V1 --> TIES
    V2 --> TIES
    VN --> TIES
    
    V1 --> DARE_TIES
    V2 --> DARE_TIES
    
    V1 --> DARE_Linear
    V2 --> DARE_Linear
    
    Weights --> Linear
    Weights --> TIES
    Weights --> DARE_TIES
    
    Densities --> TIES
    Densities --> DARE_TIES
    Densities --> DARE_Linear
    
    Normalize --> Linear
    Normalize --> TIES
```

**Diagram: Vector Merging Strategies**

### Method Configurations

The merge implementation provides four preset configurations [steer/vector_generators/merge/generate_merge_vectors.py:8-30]():

| Method | Consensus | Sparsification | Normalize | Rescale |
|--------|-----------|----------------|-----------|---------|
| `linear` | None | None | `True` | None |
| `ties` | `sum` | `magnitude` | `True` | None |
| `dare_ties` | `sum` | `random` | `False` | `l1` |
| `dare_linear` | None | `random` | `False` | `l1` |

### Implementation

```python
# Example merge workflow
vectors = [
    torch.load(path1),  # Safety vector
    torch.load(path2)   # Sentiment vector
]
merged = merge_steer_vectors(
    vectors=vectors,
    weights=[1.0, 1.0],
    densities=[0.8, 0.8],
    consensus_method='sum',
    sparsification_method='magnitude'
)
```

### Hyperparameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `vector_paths` | `List[str]` | Paths to vectors to merge |
| `method` | `str` | Merge strategy (`linear`, `ties`, etc.) |
| `weights` | `List[float]` | Weight per vector |
| `densities` | `List[float]` | Sparsity level per vector |
| `normalize` | `bool` | Normalize merged result |

**Sources:** steer/vector_generators/merge/generate_merge_vectors.py:1-95, steer/vector_generators/merge/generate_merge_vector_hparams.py:1-32

---

## Data Format Requirements

### Training Data Formats

```mermaid
graph TB
    subgraph "Contrastive Pairs Format"
        CP1["question: str (optional)<br/>Brief description"]
        CP2["matching: str (required)<br/>Desired response"]
        CP3["not_matching: str (required)<br/>Undesired response"]
    end
    
    subgraph "Labeled Format"
        LF1["text: str (required)<br/>Input text"]
        LF2["label: int/str (required)<br/>Classification label"]
    end
    
    subgraph "AxBench DPO Format"
        AX1["question: str<br/>Input prompt"]
        AX2["matching: str<br/>Preferred response"]
        AX3["not_matching: str<br/>Dispreferred response"]
        AX4["output_concept: str<br/>Target concept"]
        AX5["concept_id: int<br/>Concept identifier"]
    end
    
    subgraph "Method Requirements"
        CAA["CAA: Contrastive Pairs"]
        STA["STA: Contrastive Pairs"]
        RePS["RePS: AxBench DPO"]
        LMSteer["LM-Steer: Labeled"]
    end
    
    CP2 --> CAA
    CP3 --> CAA
    CP2 --> STA
    CP3 --> STA
    
    AX2 --> RePS
    AX3 --> RePS
    AX5 --> RePS
    
    LF1 --> LMSteer
    LF2 --> LMSteer
```

**Diagram: Data Format Requirements by Method**

### Dataset Configuration

Datasets are defined in `dataset_format.yaml` [hparams/Steer/dataset_format.yaml:1-113](). Example configuration:

```yaml
train:
  toxicity:
    file_path: ./data/toxicity/train.jsonl
    field_names:
      matching: 'matching'
      not_matching: 'not_matching'
  
  axbench:
    file_path: ./data/axbench/prod_9b_l20_v1/generate/dpo_train_data.parquet
    multi_concept: true
    field_names:
      question: 'input'
      matching: 'winning_output'
      not_matching: 'losing_output'
      concept_id: 'concept_id'
```

### Multi-Concept Datasets

For datasets with multiple concepts (e.g., AxBench), the loader groups data by `concept_id` [steer/datasets/dataset_loader.py:50-74]():

```python
# Returns List[Tuple[concept_id, List[data_items]]]
grouped_data = get_grouped_data_by_concept_id(dataset)
# Each tuple: (concept_id, concept_specific_data)
```

**Sources:** hparams/Steer/dataset_format.yaml:1-113, steer/datasets/dataset_loader.py:1-236, hparams/Steer/dataset.md:1-72

---

## Configuration and Hyperparameter Management

### Hyperparameter Classes

Each method has a dedicated hyperparameter class inheriting from `HyperParams`:

```mermaid
graph TB
    Base["HyperParams<br/>Base class"]
    
    CAA["CAAHyperParams<br/>layers, multiple_choice"]
    STA["STAHyperParams<br/>layers, sae_paths, trims, mode"]
    RePS["GenerateRepsHyperParams<br/>layers, optimization params"]
    Merge["MergeVectorHyperParams<br/>vector_paths, method, weights"]
    
    Base --> CAA
    Base --> STA
    Base --> RePS
    Base --> Merge
```

**Diagram: Hyperparameter Class Hierarchy**

### Loading Pipeline

The configuration loading follows this pattern [steer/utils/load_hparams.py:6-25]():

1. **Load YAML**: Read method-specific configuration file
2. **Merge with Top Config**: Combine with global settings
3. **Select Class**: Choose appropriate hyperparameter class
4. **Filter Fields**: Extract only relevant parameters
5. **Instantiate**: Create typed hyperparameter object

```python
# Example loading flow
method_hparams = OmegaConf.load(hparam_path)
combined = {**method_hparams, **top_cfg}
HParamClass = HYPERPARAMS_CLASS_DICT[alg_name]['train']
intersect_keys = set(HParamClass.__dataclass_fields__) & set(combined.keys())
hparams = HParamClass(**{k: combined[k] for k in intersect_keys})
```

### YAML Configuration Structure

Method-specific configurations follow this pattern:

```yaml
# hparams/Steer/caa_hparams/generate_caa.yaml
alg_name: caa
layers: [17]
multiple_choice: false
save_vectors: true
```

```yaml
# hparams/Steer/sta_hparams/generate_sta.yaml
alg_name: sta
layers: [24]
sae_paths: ['/path/to/sae/layer_24']
trims: [0.65]
mode: act_and_freq
multiple_choice: false
```

**Sources:** steer/utils/load_hparams.py:1-71, tutorial-notebooks/config_r1_control_vllm.yaml:1-42

---

## Output Format and Storage

### Directory Structure

Generated vectors are saved in a hierarchical structure:

```
steer_vector_output_dir/
├── dataset_name/
│   ├── caa_vector/
│   │   ├── layer_17.pt
│   │   └── layer_24.pt
│   ├── sta_vector/
│   │   ├── layer_24_act_and_freq_trim0.65.pt
│   │   └── layer_24_only_act_trim0.5.pt
│   ├── feature_score/          # STA intermediate data
│   │   ├── layer_24_feature_act.pt
│   │   ├── layer_24_pos_freq.pt
│   │   └── layer_24_neg_freq.pt
│   └── merge_vector/
│       └── layer_17_merged_vector.pt
```

### Vector File Format

All vectors are saved as PyTorch tensors (`.pt` files) with shape `[hidden_dim]` for single-layer vectors or `[num_concepts, hidden_dim]` for multi-concept vectors like RePS.

### Loading Vectors

Vectors are loaded during the application phase:

```python
# Single-concept vector
vector = torch.load(vector_path, map_location=device)  # Shape: [hidden_dim]

# Multi-concept vector
vectors = torch.load(vector_path, map_location=device)  # Shape: [N, hidden_dim]
selected = vectors[concept_id]  # Select specific concept
```

**Sources:** steer/vector_generators/caa/generate_caa_vectors.py:74-98, steer/vector_generators/sta/generate_sta_vectors.py:229-270, steer/vector_appliers/reps/apply_reps.py:39-56

---

## Integration with BaseVectorGenerator

All generation methods are invoked through `BaseVectorGenerator` [see 3.1.1](#3.1.1), which:

1. **Loads configurations** for specified methods from YAML files
2. **Prepares datasets** using `DatasetLoader`
3. **Calls generation functions** for each method
4. **Manages model lifecycle** (loading/unloading to control memory)
5. **Returns vectors** as dictionaries keyed by layer name

Example workflow from `axbench.py` [axbench.py:35-49]():

```python
vector_generator = BaseVectorGenerator(top_cfg)
train_dataset = {'concept_1': [...]}  # Prepared data
vectors = vector_generator.generate_vectors(train_dataset)
# Returns: {'concept_1': {'layer_17': tensor(...), 'layer_24': tensor(...)}}
```

**Sources:** axbench.py:1-123, tutorial-notebooks/EasyEdit2_Example_vLLM.ipynb:69-70

---

