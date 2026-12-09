<!-- source: DeepWiki mcp.deepwiki.com · repo mlfoundations/model-soups · page 3 Model Combination Techniques · fetched 2026-11-28 -->

# Model Combination Techniques

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [datasets/imagenet.py](datasets/imagenet.py)
- [learned_bylayer.py](learned_bylayer.py)
- [main.py](main.py)

</details>



This document covers the different approaches implemented in the model-soups repository for combining multiple fine-tuned models into unified "soup" models. The techniques range from simple parameter averaging to learned optimization of combination weights.

For information about the main execution pipeline that orchestrates these techniques, see [Core Pipeline](#2). For details about individual model evaluation that feeds into these combination methods, see [Individual Model Evaluation](#2.2).

## Overview of Model Combination Approaches

The repository implements four distinct model combination strategies, each with different computational requirements and performance characteristics:

```mermaid
graph TB
    subgraph "Input Models"
        BaseModel["base_model (ViT-B/32)"]
        Models["72 Fine-tuned Models<br/>model_0.pt ... model_71.pt"]
    end
    
    subgraph "Combination Techniques"
        UniformSoup["Uniform Soup<br/>Equal weight averaging"]
        GreedySoup["Greedy Soup<br/>Validation-driven selection"]
        LearnedByLayer["Learned By Layer<br/>AlphaWrapper optimization"]
        WiseFT["WiSE-FT<br/>Zero-shot interpolation"]
    end
    
    subgraph "Evaluation Framework"
        TestFunction["test_model_on_dataset()"]
        ModelCombination["get_model_from_sd()"]
    end
    
    subgraph "Output Results"
        UniformResults["uniform_soup_results.jsonl"]
        GreedyResults["greedy_soup_results.jsonl"]
        LearnedModel["Optimized Combined Model"]
    end
    
    BaseModel --> UniformSoup
    BaseModel --> GreedySoup
    BaseModel --> LearnedByLayer
    BaseModel --> WiseFT
    
    Models --> UniformSoup
    Models --> GreedySoup
    Models --> LearnedByLayer
    Models --> WiseFT
    
    UniformSoup --> ModelCombination
    GreedySoup --> ModelCombination
    LearnedByLayer --> ModelCombination
    
    ModelCombination --> TestFunction
    TestFunction --> UniformResults
    TestFunction --> GreedyResults
    TestFunction --> LearnedModel
```

**Sources:** [main.py:108-199](), [learned_bylayer.py:90-111]()

## Technical Implementation Comparison

The four techniques differ significantly in their computational requirements, memory usage, and optimization strategy:

| Technique | Memory Requirements | Computational Cost | Optimization Strategy | Primary Implementation |
|-----------|-------------------|-------------------|---------------------|----------------------|
| Uniform Soup | Low (sequential loading) | O(n) model loads | None (equal weights) | `main.py:113-124` |
| Greedy Soup | Low (sequential loading) | O(n²) evaluations | Greedy validation-based | `main.py:162-185` |
| Learned By Layer | High (490GB+ RAM) | O(epochs × batches) | End-to-end gradient descent | `AlphaWrapper` class |
| WiSE-FT | Low | O(1) interpolation | Fixed interpolation coefficient | External implementation |

**Sources:** [main.py:113-185](), [learned_bylayer.py:6-7](), [learned_bylayer.py:90-111]()

## Parameter Combination Strategies

Each technique employs a different mathematical approach to combine model parameters:

```mermaid
graph LR
    subgraph "Uniform Soup Strategy"
        U1["θ_uniform = (1/N) × Σθ_i"]
        U2["Equal weights: w_i = 1/N"]
    end
    
    subgraph "Greedy Soup Strategy"  
        G1["Start: θ_greedy = θ_best"]
        G2["Test: θ_temp = (k×θ_greedy + θ_new)/(k+1)"]
        G3["Accept if: val_acc(θ_temp) > val_acc(θ_greedy)"]
    end
    
    subgraph "Learned By Layer Strategy"
        L1["θ_learned = Σα_ij × θ_ij"]
        L2["α_ij = softmax(α_raw_ij)"]
        L3["Optimize: α_raw, β via gradient descent"]
    end
    
    subgraph "WiSE-FT Strategy"
        W1["θ_wise = λ×θ_zeroshot + (1-λ)×θ_finetuned"]
        W2["Fixed interpolation coefficient λ"]
    end
```

**Sources:** [main.py:121-123](), [main.py:169-173](), [learned_bylayer.py:104-110]()

## Implementation Architecture

The model combination system follows a consistent architecture pattern across all techniques:

```mermaid
graph TB
    subgraph "State Dict Management"
        LoadSD["torch.load(model_path)"]
        CombineSD["Parameter combination logic"]
        CreateModel["get_model_from_sd(combined_sd, base_model)"]
    end
    
    subgraph "Evaluation Pipeline"
        ModelWrapper["ModelWrapper(model, feature_dim, num_classes)"]
        DatasetLoop["for dataset_cls in datasets"]
        TestModel["test_model_on_dataset(model, dataset)"]
    end
    
    subgraph "Results Storage"
        ResultsDict["results = {'model_name': name, 'dataset': accuracy}"]
        WriteJSONL["json.dumps(results) to *.jsonl"]
    end
    
    LoadSD --> CombineSD
    CombineSD --> CreateModel
    CreateModel --> ModelWrapper
    ModelWrapper --> DatasetLoop
    DatasetLoop --> TestModel
    TestModel --> ResultsDict
    ResultsDict --> WriteJSONL
```

**Sources:** [main.py:89-106](), [main.py:125-138](), [utils.py]()

## Advanced Combination: AlphaWrapper Implementation

The learned by layer approach uses a sophisticated `AlphaWrapper` class that enables end-to-end optimization of combination weights:

```mermaid
graph TB
    subgraph "AlphaWrapper Architecture"
        ParamsList["paramslist: List[Tuple[Tensor]]<br/>All model parameters"]
        AlphaRaw["alpha_raw: Parameter<br/>Learnable combination weights"]
        Beta["beta: Parameter<br/>Output scaling factor"]
        Model["model: Base model instance"]
        Names["names: Parameter name mapping"]
    end
    
    subgraph "Forward Pass Process"
        Softmax["alpha = softmax(alpha_raw, dim=1)"]
        WeightedSum["params = Σ(p_i × alpha_i)"]
        LoadWeights["load_weights(model, names, params)"]
        Forward["output = beta × model(input)"]
    end
    
    subgraph "Training Loop"
        Optimizer["AdamW(lr=0.05, weight_decay=0)"]
        Loss["CrossEntropyLoss"]
        BackProp["loss.backward()"]
        Update["optimizer.step()"]
    end
    
    ParamsList --> WeightedSum
    AlphaRaw --> Softmax
    Softmax --> WeightedSum
    WeightedSum --> LoadWeights
    LoadWeights --> Forward
    Beta --> Forward
    
    Forward --> Loss
    Loss --> BackProp
    BackProp --> Update
    Update --> AlphaRaw
    Update --> Beta
```

**Sources:** [learned_bylayer.py:90-111](), [learned_bylayer.py:181-218]()

## Performance and Resource Considerations

Each combination technique has distinct characteristics that affect practical deployment:

### Memory Requirements
- **Uniform/Greedy Soups**: Sequential loading requires only single model memory footprint
- **Learned By Layer**: Simultaneous loading of all 72 models requires ~490GB RAM
- **Model Storage**: Each model checkpoint is loaded via `torch.load(model_path)`

### Computational Complexity
- **Uniform Soup**: O(n) - single pass through all models
- **Greedy Soup**: O(n²) - validation evaluation for each potential addition
- **Learned By Layer**: O(epochs × batches) - full training loop with gradient computation

### Evaluation Framework
All techniques use the same evaluation infrastructure:
- **Dataset Coverage**: 7 datasets via `[ImageNet2p, ImageNet, ImageNetV2, ImageNetSketch, ImageNetR, ObjectNet, ImageNetA]`
- **Accuracy Computation**: Standardized through `test_model_on_dataset()`
- **Results Format**: Consistent JSONL output with `{'model_name': str, 'dataset': float}` structure

**Sources:** [main.py:96-103](), [main.py:162-177](), [learned_bylayer.py:142-218]()

---

