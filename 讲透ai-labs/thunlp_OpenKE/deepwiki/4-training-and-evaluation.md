<!-- source: DeepWiki mcp.deepwiki.com · repo thunlp/OpenKE · page 4 Training and Evaluation · fetched 2026-11-19 -->

# Training and Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/train_analogy_WN18RR.py](examples/train_analogy_WN18RR.py)
- [examples/train_complex_WN18RR.py](examples/train_complex_WN18RR.py)
- [examples/train_distmult_WN18RR.py](examples/train_distmult_WN18RR.py)
- [examples/train_distmult_WN18RR_adv.py](examples/train_distmult_WN18RR_adv.py)
- [examples/train_rotate_WN18RR_adv.py](examples/train_rotate_WN18RR_adv.py)
- [examples/train_simple_WN18RR.py](examples/train_simple_WN18RR.py)
- [openke/module/model/HolE.py](openke/module/model/HolE.py)

</details>



This document explains how to train knowledge graph embedding models and evaluate their performance using OpenKE. This page covers the training pipeline, evaluation methodology, and performance metrics used for knowledge graph embedding tasks. For information about specific models, see [Knowledge Graph Embedding Models](#3).

## Overview of Training and Evaluation Process

OpenKE provides a complete framework for training and evaluating knowledge graph embedding models. The process follows these main steps:

1. Data loading for training and testing
2. Model definition and initialization
3. Loss function and optimization strategy configuration
4. Model training
5. Model evaluation using link prediction

```mermaid
flowchart LR
    DataLoad["Data Loading"] --> ModelInit["Model Initialization"]
    ModelInit --> LossConfig["Loss Configuration"]
    LossConfig --> Training["Training Process"]
    Training --> Checkpoint["Save Checkpoint"]
    Checkpoint --> LoadModel["Load Model"]
    LoadModel --> Evaluation["Evaluation"]
    Evaluation --> Metrics["Performance Metrics"]
```

Sources: [examples/train_rotate_WN18RR_adv.py](), [examples/train_simple_WN18RR.py](), [examples/train_distmult_WN18RR.py]()

## Training Pipeline

The training pipeline in OpenKE provides a standardized approach to train various knowledge graph embedding models with different loss functions and optimization strategies.

```mermaid
flowchart TD
    subgraph DataLoading ["Data Loading"]
        TrainDataLoader["TrainDataLoader"]
        train_data["train2id.txt"]
        entity_data["entity2id.txt"]
        relation_data["relation2id.txt"]
        
        train_data --> TrainDataLoader
        entity_data --> TrainDataLoader
        relation_data --> TrainDataLoader
    end
    
    subgraph ModelDefinition ["Model Definition"]
        ModelClass["Model (TransE, RotatE, etc.)"]
        ent_tot["Entity Count"]
        rel_tot["Relation Count"]
        dim["Embedding Dimension"]
        other_params["Other Model Params"]
        
        ent_tot --> ModelClass
        rel_tot --> ModelClass
        dim --> ModelClass
        other_params --> ModelClass
    end
    
    subgraph LossStrategy ["Loss & Strategy"]
        Loss["Loss Function"]
        Strategy["NegativeSampling Strategy"]
        
        ModelClass --> Strategy
        Loss --> Strategy
    end
    
    subgraph Training ["Training Configuration"]
        Trainer["Trainer Class"]
        train_times["Training Epochs"]
        alpha["Learning Rate"]
        optimizer["Optimizer (adam, adagrad)"]
        
        Strategy --> Trainer
        TrainDataLoader --> Trainer
        train_times --> Trainer
        alpha --> Trainer
        optimizer --> Trainer
    end
    
    Training --> SaveModel["Save Model Checkpoint"]
```

Sources: [examples/train_rotate_WN18RR_adv.py:8-43](), [examples/train_simple_WN18RR.py:8-42](), [examples/train_complex_WN18RR.py:8-41]()

### Data Loading

The training process begins with loading the knowledge graph dataset using the `TrainDataLoader` class. This class processes the dataset files and prepares the data for training.

```python
train_dataloader = TrainDataLoader(
    in_path = "./benchmarks/WN18RR/", 
    batch_size = 2000,
    threads = 8,
    sampling_mode = "cross", 
    bern_flag = 0, 
    filter_flag = 1, 
    neg_ent = 64,
    neg_rel = 0
)
```

Key parameters of `TrainDataLoader`:
- `in_path`: Path to the dataset directory
- `batch_size`: Number of triples in each batch
- `threads`: Number of threads for data loading
- `sampling_mode`: Method for sampling ("normal" or "cross")
- `bern_flag`: Whether to use Bernoulli sampling
- `filter_flag`: Whether to filter known valid triples during negative sampling
- `neg_ent`: Number of negative entity samples per positive triple
- `neg_rel`: Number of negative relation samples per positive triple

Sources: [examples/train_rotate_WN18RR_adv.py:8-18](), [examples/train_simple_WN18RR.py:8-18]()

### Model Initialization

After loading the data, the next step is to initialize the knowledge graph embedding model. OpenKE supports various models including TransE, TransR, DistMult, ComplEx, RotatE, etc.

Example of initializing a RotatE model:

```python
rotate = RotatE(
    ent_tot = train_dataloader.get_ent_tot(),
    rel_tot = train_dataloader.get_rel_tot(),
    dim = 1024,
    margin = 6.0,
    epsilon = 2.0,
)
```

Common parameters for model initialization:
- `ent_tot`: Total number of entities
- `rel_tot`: Total number of relations
- `dim`: Dimension of embeddings
- `margin`: Margin value for some loss functions
- `epsilon`: Epsilon parameter for some loss functions

Sources: [examples/train_rotate_WN18RR_adv.py:23-30](), [examples/train_simple_WN18RR.py:23-28](), [examples/train_distmult_WN18RR.py:23-28]()

### Loss Functions and Optimization Strategies

OpenKE provides several loss functions and optimization strategies to train knowledge graph embedding models effectively.

Common loss functions:
- `SigmoidLoss`: Sigmoid-based loss function, supports adversarial negative sampling
- `SoftplusLoss`: Softplus-based loss function
- `MarginLoss`: Margin-based ranking loss function

The `NegativeSampling` strategy wraps the model and loss function together:

```python
model = NegativeSampling(
    model = rotate, 
    loss = SigmoidLoss(adv_temperature = 2),
    batch_size = train_dataloader.get_batch_size(), 
    regul_rate = 0.0
)
```

Key parameters:
- `model`: The knowledge graph embedding model
- `loss`: The loss function
- `batch_size`: Batch size for training
- `regul_rate`: Regularization rate for L2 regularization
- `l3_regul_rate`: Regularization rate for L3 regularization (used in some models)

Sources: [examples/train_rotate_WN18RR_adv.py:32-38](), [examples/train_distmult_WN18RR_adv.py:32-38](), [examples/train_simple_WN18RR.py:31-36]()

### Training Process

The training process is managed by the `Trainer` class, which handles the optimization and training loop:

```python
trainer = Trainer(
    model = model, 
    data_loader = train_dataloader, 
    train_times = 6000, 
    alpha = 2e-5, 
    use_gpu = True, 
    opt_method = "adam"
)
trainer.run()
model.save_checkpoint('./checkpoint/model.ckpt')
```

Key parameters:
- `model`: The wrapped model with negative sampling strategy
- `data_loader`: The training data loader
- `train_times`: Number of training epochs
- `alpha`: Learning rate
- `use_gpu`: Whether to use GPU for training
- `opt_method`: Optimization method ("adam", "adagrad", "sgd", etc.)

Sources: [examples/train_rotate_WN18RR_adv.py:41-43](), [examples/train_complex_WN18RR.py:39-41](), [examples/train_distmult_WN18RR_adv.py:41-43]()

## Evaluation Methodology

OpenKE evaluates knowledge graph embedding models using the link prediction task. This section explains the evaluation process and metrics used.

```mermaid
flowchart TD
    subgraph DataLoading ["Test Data Loading"]
        TestDataLoader["TestDataLoader"]
        test_data["test2id.txt"]
        entity_data["entity2id.txt"]
        relation_data["relation2id.txt"]
        
        test_data --> TestDataLoader
        entity_data --> TestDataLoader
        relation_data --> TestDataLoader
    end
    
    subgraph ModelLoading ["Model Loading"]
        LoadModel["Load Model Checkpoint"]
        ModelClass["Model (TransE, RotatE, etc.)"]
        
        LoadModel --> ModelClass
    end
    
    subgraph Evaluation ["Evaluation Configuration"]
        Tester["Tester Class"]
        type_constrain["Type Constraint Option"]
        
        ModelClass --> Tester
        TestDataLoader --> Tester
        type_constrain --> Tester
    end
    
    subgraph Metrics ["Evaluation Metrics"]
        link_prediction["run_link_prediction()"]
        hits10["Hits@10"]
        hits3["Hits@3"]
        hits1["Hits@1"]
        mr["Mean Rank (MR)"]
        mrr["Mean Reciprocal Rank (MRR)"]
        
        Tester --> link_prediction
        link_prediction --> hits10
        link_prediction --> hits3
        link_prediction --> hits1
        link_prediction --> mr
        link_prediction --> mrr
    end
```

Sources: [examples/train_rotate_WN18RR_adv.py:45-48](), [examples/train_simple_WN18RR.py:44-47](), [README.md:47-58]()

### Link Prediction Task

The link prediction task evaluates a model's ability to predict missing entities in a triple. For each test triple (h, r, t), the evaluation procedure:

1. Replaces the head entity h with every entity in the knowledge graph
2. Computes scores for all corrupted triples (h', r, t)
3. Ranks the entities based on the scores
4. Gets the rank of the correct entity h
5. Repeats the procedure for the tail entity t

```mermaid
flowchart TD
    original_triplet["Original Triplet (h,r,t)"]
    
    subgraph HeadPrediction ["Head Prediction"]
        corrupt_head["Replace Head with All Entities"]
        score_head["Score All Corrupted Triples"]
        rank_head["Rank Scores"]
        get_position_head["Get Position of Original Triple"]
    end
    
    subgraph TailPrediction ["Tail Prediction"]
        corrupt_tail["Replace Tail with All Entities"]
        score_tail["Score All Corrupted Triples"]
        rank_tail["Rank Scores"]
        get_position_tail["Get Position of Original Triple"]
    end
    
    subgraph FilteredSetting ["Filtered Setting"]
        remove_known["Remove Known Triples from Ranking"]
    end
    
    subgraph TypeConstraint ["Type Constraint"]
        use_limited_entities["Use Limited Entity Set Based on Relation"]
    end
    
    subgraph Metrics ["Calculate Metrics"]
        hits10["Hits@10"]
        hits3["Hits@3"]
        hits1["Hits@1"]
        mr["Mean Rank (MR)"]
        mrr["Mean Reciprocal Rank (MRR)"]
    end
    
    original_triplet --> HeadPrediction
    original_triplet --> TailPrediction
    corrupt_head --> score_head
    score_head --> rank_head
    rank_head --> get_position_head
    corrupt_tail --> score_tail
    score_tail --> rank_tail
    rank_tail --> get_position_tail
    FilteredSetting --> rank_head
    FilteredSetting --> rank_tail
    TypeConstraint --> corrupt_head
    TypeConstraint --> corrupt_tail
    get_position_head --> Metrics
    get_position_tail --> Metrics
```

Sources: [README.md:51-53]()

### Evaluation in OpenKE

Evaluation in OpenKE is performed using the `TestDataLoader` and `Tester` classes:

```python
test_dataloader = TestDataLoader("./benchmarks/WN18RR/", "link")
model.load_checkpoint('./checkpoint/model.ckpt')
tester = Tester(model = model, data_loader = test_dataloader, use_gpu = True)
tester.run_link_prediction(type_constrain = False)
```

Key parameters:
- `model`: The knowledge graph embedding model
- `data_loader`: The test data loader
- `use_gpu`: Whether to use GPU for evaluation
- `type_constrain`: Whether to use type constraints during evaluation

Sources: [examples/train_rotate_WN18RR_adv.py:45-48](), [examples/train_distmult_WN18RR.py:44-47]()

### Evaluation Metrics

OpenKE reports the following evaluation metrics for link prediction:

| Metric | Description |
|--------|-------------|
| Hits@10 | Proportion of correct entities ranked in the top 10 |
| Hits@3 | Proportion of correct entities ranked in the top 3 |
| Hits@1 | Proportion of correct entities ranked in the top 1 (equivalent to accuracy) |
| MR | Mean Rank - average rank of correct entities |
| MRR | Mean Reciprocal Rank - average of reciprocal ranks (1/rank) of correct entities |

All metrics are reported under two settings:
- **Raw**: All corrupted triples are considered in ranking
- **Filter**: Corrupted triples that appear in training, validation, or test sets are removed from ranking

Sources: [README.md:52-54]()

### Type Constraint

For large knowledge graphs with many entities, evaluating all possible entity replacements can be computationally expensive. OpenKE supports "type constraint" setting, which limits the entities used for corruption based on their relation types.

The type constraints are specified in the `type_constrain.txt` file, which defines valid head and tail entity types for each relation. This approach significantly reduces the computational cost while maintaining the evaluation quality.

To use type constraints during evaluation:

```python
tester.run_link_prediction(type_constrain = True)
```

Sources: [README.md:58-59]()

## Performance Benchmarks

OpenKE has been used to implement and evaluate many knowledge graph embedding models on standard datasets. The table below shows the performance (Hits@10 filtered) of different models on WN18RR and FB15K237 datasets:

| Model | WN18RR | FB15K237 |
|-------|--------|----------|
| TransE | 0.512 | 0.476 |
| TransH | 0.507 | 0.490 |
| TransR | 0.519 | 0.511 |
| TransD | 0.508 | 0.487 |
| DistMult | 0.479 | 0.419 |
| ComplEx | 0.485 | 0.426 |
| RotatE | 0.549 | 0.479 |
| RotatE+adv | 0.565 | 0.522 |

The results show that RotatE with adversarial negative sampling achieves the best performance, followed by TransR.

Sources: [README.md:60-76]()

## Example Usage

Below is a complete example of training and evaluating the RotatE model with adversarial negative sampling on the WN18RR dataset:

```python
# Import necessary modules
import openke
from openke.config import Trainer, Tester
from openke.module.model import RotatE
from openke.module.loss import SigmoidLoss
from openke.module.strategy import NegativeSampling
from openke.data import TrainDataLoader, TestDataLoader

# Load training data
train_dataloader = TrainDataLoader(
    in_path = "./benchmarks/WN18RR/", 
    batch_size = 2000,
    threads = 8,
    sampling_mode = "cross", 
    bern_flag = 0, 
    filter_flag = 1, 
    neg_ent = 64,
    neg_rel = 0
)

# Load test data
test_dataloader = TestDataLoader("./benchmarks/WN18RR/", "link")

# Define the RotatE model
rotate = RotatE(
    ent_tot = train_dataloader.get_ent_tot(),
    rel_tot = train_dataloader.get_rel_tot(),
    dim = 1024,
    margin = 6.0,
    epsilon = 2.0,
)

# Define the loss function with adversarial negative sampling
model = NegativeSampling(
    model = rotate, 
    loss = SigmoidLoss(adv_temperature = 2),
    batch_size = train_dataloader.get_batch_size(), 
    regul_rate = 0.0
)

# Train the model
trainer = Trainer(
    model = model, 
    data_loader = train_dataloader, 
    train_times = 6000, 
    alpha = 2e-5, 
    use_gpu = True, 
    opt_method = "adam"
)
trainer.run()
rotate.save_checkpoint('./checkpoint/rotate.ckpt')

# Evaluate the model
rotate.load_checkpoint('./checkpoint/rotate.ckpt')
tester = Tester(model = rotate, data_loader = test_dataloader, use_gpu = True)
tester.run_link_prediction(type_constrain = False)
```

Sources: [examples/train_rotate_WN18RR_adv.py]()

## Best Practices

Here are some best practices for training and evaluating knowledge graph embedding models using OpenKE:

1. **Model Selection**: Choose the appropriate model based on your knowledge graph characteristics. For example:
   - TransE/TransH work well for simple relations
   - TransR/TransD work better for complex relations
   - RotatE performs well on datasets with various relation patterns

2. **Hyperparameter Tuning**:
   - Embedding dimension: Higher dimensions often yield better performance but require more resources
   - Learning rate: Typically in the range of 0.001 to 0.00001
   - Batch size: Larger batch sizes make training more stable but require more memory
   - Training epochs: Depends on the dataset size and model complexity

3. **Negative Sampling**:
   - Adversarial negative sampling often improves performance for complex models
   - The number of negative samples (neg_ent) significantly affects model performance
   - Filter_flag=1 is recommended to filter known valid triples during negative sampling

4. **Regularization**:
   - L2 regularization (regul_rate) helps prevent overfitting
   - L3 regularization (l3_regul_rate) is useful for some models like ComplEx

5. **Evaluation**:
   - Always use the filtered setting for reporting final results
   - Consider using type constraint for large knowledge graphs
   - Compare multiple metrics (Hits@1, Hits@10, MRR) for a comprehensive evaluation

Sources: [examples/train_distmult_WN18RR_adv.py](), [examples/train_complex_WN18RR.py](), [examples/train_distmult_WN18RR.py](), [examples/train_rotate_WN18RR_adv.py]()

---

