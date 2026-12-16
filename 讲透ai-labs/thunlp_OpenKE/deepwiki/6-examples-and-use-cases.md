<!-- source: DeepWiki mcp.deepwiki.com · repo thunlp/OpenKE · page 6 Examples and Use Cases · fetched 2026-11-19 -->

# Examples and Use Cases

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



This page provides practical demonstrations and usage patterns for OpenKE, a knowledge graph embedding toolkit. It covers how to use OpenKE to train and evaluate different knowledge embedding models, and shows integration examples with the broader OpenSKL ecosystem. For detailed information about specific models, refer to [Knowledge Graph Embedding Models](#3), and for training methodologies, see [Training and Evaluation](#4).

## Basic Usage Pattern

OpenKE follows a consistent workflow pattern for training and evaluating knowledge graph embedding models. This pattern is demonstrated in the example scripts provided in the repository.

```mermaid
flowchart LR
    subgraph "Typical OpenKE Workflow"
        A["DataLoader Setup"] --> B["Model Initialization"]
        B --> C["Loss Function Definition"]
        C --> D["Training Configuration"]
        D --> E["Model Training"]
        E --> F["Checkpoint Saving"]
        F --> G["Model Evaluation"]
    end
```

Sources: [examples/train_distmult_WN18RR.py](), [examples/train_complex_WN18RR.py](), [examples/train_rotate_WN18RR_adv.py]()

The following diagram shows how the key components from the example scripts map to actual code entities:

```mermaid
classDiagram
    class TrainDataLoader{
        in_path
        batch_size/nbatches
        threads
        sampling_mode
        bern_flag
        filter_flag
        neg_ent
        neg_rel
        get_ent_tot()
        get_rel_tot()
        get_batch_size()
    }
    
    class TestDataLoader{
        data_path
        test_type
    }
    
    class ModelClass{
        ent_tot
        rel_tot
        dim
        margin
        epsilon
        save_checkpoint()
        load_checkpoint()
    }
    
    class NegativeSampling{
        model
        loss
        batch_size
        regul_rate
    }
    
    class Trainer{
        model
        data_loader
        train_times
        alpha
        use_gpu
        opt_method
        run()
    }
    
    class Tester{
        model
        data_loader
        use_gpu
        run_link_prediction()
    }
    
    TrainDataLoader --> ModelClass : provides entity/relation counts
    ModelClass --> NegativeSampling : model input
    NegativeSampling --> Trainer : model input
    TrainDataLoader --> Trainer : data_loader input
    TestDataLoader --> Tester : data_loader input
    ModelClass --> Tester : model input
```

Sources: [examples/train_distmult_WN18RR.py](), [examples/train_complex_WN18RR.py]()

## Example Scripts

OpenKE provides several example scripts that demonstrate how to train and evaluate different knowledge graph embedding models. These scripts follow the workflow pattern described above and can be used as templates for your own experiments.

### Common Structure of Example Scripts

All example scripts in OpenKE follow a similar structure:

1. Import required modules and components
2. Set up data loaders for training and testing
3. Define the model with appropriate parameters
4. Configure the loss function and training strategy
5. Train the model and save a checkpoint
6. Evaluate the model on test data

### Translation-based Models Example

The following example demonstrates how to train and evaluate a TransE model on the FB15K237 dataset:

```mermaid
sequenceDiagram
    participant User
    participant DataLoader as "TrainDataLoader/TestDataLoader"
    participant Model as "TransE Model"
    participant Strategy as "NegativeSampling"
    participant Trainer as "Trainer"
    participant Tester as "Tester"
    
    User->>DataLoader: Initialize with FB15K237 path
    User->>Model: Create TransE model
    User->>Strategy: Configure NegativeSampling with model
    User->>Trainer: Setup trainer with model & dataloader
    User->>Trainer: Start training (trainer.run())
    Trainer->>Model: Train model
    User->>Model: Save checkpoint
    User->>Model: Load checkpoint for testing
    User->>Tester: Initialize tester with model & test_dataloader
    User->>Tester: Evaluate with run_link_prediction()
    Tester->>User: Return evaluation metrics
```

Sources: [README.md:94-99]()

### Complex Space Models Example

Here's an example of training the RotatE model with adversarial negative sampling on the WN18RR dataset:

```python
# Key components from examples/train_rotate_WN18RR_adv.py

# 1. Data loading
train_dataloader = TrainDataLoader(
    in_path = "./benchmarks/WN18RR/", 
    batch_size = 2000,
    sampling_mode = "cross", 
    neg_ent = 64
)
test_dataloader = TestDataLoader("./benchmarks/WN18RR/", "link")

# 2. Model definition
rotate = RotatE(
    ent_tot = train_dataloader.get_ent_tot(),
    rel_tot = train_dataloader.get_rel_tot(),
    dim = 1024,
    margin = 6.0
)

# 3. Loss function with adversarial learning
model = NegativeSampling(
    model = rotate, 
    loss = SigmoidLoss(adv_temperature = 2)
)

# 4. Training
trainer = Trainer(model=model, data_loader=train_dataloader, 
                  train_times=6000, alpha=2e-5, use_gpu=True)
trainer.run()

# 5. Evaluation
tester = Tester(model=rotate, data_loader=test_dataloader, use_gpu=True)
tester.run_link_prediction(type_constrain=False)
```

Sources: [examples/train_rotate_WN18RR_adv.py]()

### Bilinear Models Example

Here's how to train and evaluate the DistMult model:

```python
# Key components from examples/train_distmult_WN18RR.py

# Model definition
distmult = DistMult(
    ent_tot = train_dataloader.get_ent_tot(),
    rel_tot = train_dataloader.get_rel_tot(),
    dim = 200
)

# Loss function
model = NegativeSampling(
    model = distmult, 
    loss = SoftplusLoss(),
    batch_size = train_dataloader.get_batch_size(), 
    regul_rate = 1.0
)

# Training
trainer = Trainer(model=model, data_loader=train_dataloader, 
                  train_times=2000, alpha=0.5, use_gpu=True, 
                  opt_method="adagrad")
```

Sources: [examples/train_distmult_WN18RR.py]()

## Advanced Usage Patterns

### Adversarial Training

OpenKE supports adversarial negative sampling for training models, which has been shown to improve performance on knowledge graph completion tasks. The following diagram illustrates how adversarial training is implemented:

```mermaid
flowchart TD
    subgraph "Adversarial Training Process"
        A["Initialize model"] --> B["Set up negative sampling"]
        B --> C["Configure SigmoidLoss with adv_temperature"]
        C --> D["Train model with adversarial learning"]
        D --> E["Evaluate model performance"]
    end
    
    subgraph "Code Components"
        F["RotatE or DistMult"] --> G["NegativeSampling"]
        G --> H["SigmoidLoss(adv_temperature=X)"]
        H --> I["Trainer(...)"]
    end
```

Sources: [examples/train_rotate_WN18RR_adv.py](), [examples/train_distmult_WN18RR_adv.py]()

Examples using adversarial training:

1. RotatE with adversarial learning:
   ```python
   # From examples/train_rotate_WN18RR_adv.py
   model = NegativeSampling(
       model = rotate, 
       loss = SigmoidLoss(adv_temperature = 2),
       batch_size = train_dataloader.get_batch_size()
   )
   ```

2. DistMult with adversarial learning:
   ```python
   # From examples/train_distmult_WN18RR_adv.py
   model = NegativeSampling(
       model = distmult, 
       loss = SigmoidLoss(adv_temperature = 0.5),
       batch_size = train_dataloader.get_batch_size(), 
       l3_regul_rate = 0.000005
   )
   ```

Sources: [examples/train_rotate_WN18RR_adv.py](), [examples/train_distmult_WN18RR_adv.py]()

### Different Loss Functions

OpenKE supports different loss functions for training knowledge graph embedding models. The most commonly used ones are:

| Loss Function | Description | Typically Used With |
|---------------|-------------|---------------------|
| `SoftplusLoss` | Standard softplus loss function | DistMult, ComplEx, SimplE, Analogy |
| `SigmoidLoss` | Sigmoid loss with optional adversarial training | TransE, RotatE, and models with adversarial training |

Sources: [examples/train_distmult_WN18RR.py](), [examples/train_complex_WN18RR.py](), [examples/train_rotate_WN18RR_adv.py]()

### Parameter Tuning

Different models and datasets require different hyperparameters for optimal performance. Here's a comparison of typical parameters used in example scripts:

| Model | Dataset | Dimension | Learning Rate (alpha) | Training Epochs | Optimizer | Regularization |
|-------|---------|-----------|----------------------|-----------------|-----------|----------------|
| DistMult | WN18RR | 200 | 0.5 | 2000 | adagrad | 1.0 |
| ComplEx | WN18RR | 200 | 0.5 | 2000 | adagrad | 1.0 |
| SimplE | WN18RR | 200 | 0.5 | 2000 | adagrad | 1.0 |
| Analogy | WN18RR | 200 | 0.5 | 2000 | adagrad | 1.0 |
| RotatE+adv | WN18RR | 1024 | 2e-5 | 6000 | adam | 0.0 |
| DistMult+adv | WN18RR | 1024 | 0.002 | 400 | adam | l3_regul_rate=0.000005 |

Sources: [examples/train_distmult_WN18RR.py](), [examples/train_complex_WN18RR.py](), [examples/train_simple_WN18RR.py](), [examples/train_analogy_WN18RR.py](), [examples/train_rotate_WN18RR_adv.py](), [examples/train_distmult_WN18RR_adv.py]()

## Integration with OpenSKL

OpenKE serves as a core component in the OpenSKL ecosystem, providing knowledge embeddings that can be used in various downstream applications.

```mermaid
flowchart TD
    subgraph "OpenKE Integration"
        A["OpenKE"] --> B["Pre-trained Embeddings"]
        B --> C["Knowledge-Plugin"]
        
        D["ERNIE"] --> E["Question Answering"]
        D["ERNIE"] --> F["Relation Extraction"]
        
        C --> G["NLP Applications"]
        C --> E
        C --> F
    end
    
    subgraph "Pre-trained Resources"
        B --- B1["Wikidata Embeddings"]
        B --- B2["Freebase Embeddings"]
        B --- B3["XLORE Embeddings"]
    end
```

Sources: [README.md:134-168]()

### Using Pre-trained Embeddings

OpenKE provides pre-trained embeddings for several large-scale knowledge graphs:

1. **Wikidata**: Contains 20,982,733 entities, 594 relations and 68,904,773 triplets
   - TransE version available
   - TransR version available for Wikidata-5M (5,040,986 entities)

2. **Freebase**: Contains 86,054,151 entities, 14,824 relations and 338,586,276 triplets
   - TransE version available

3. **XLORE**: Contains 10,572,209 entities, 138,581 relations and 35,954,249 triplets
   - TransE version available

These pre-trained embeddings can be downloaded from the OpenKE website and used directly in downstream applications.

Sources: [README.md:154-165]()

### Knowledge-Plugin Integration

The pre-trained knowledge embeddings from OpenKE can be used with Knowledge-Plugin to enhance pre-trained language models:

```mermaid
sequenceDiagram
    participant OpenKE
    participant ResourceDB as "Pre-trained Embeddings"
    participant KPlugin as "Knowledge-Plugin"
    participant BERT as "Pre-trained Language Model"
    participant Application as "NLP Application"
    
    OpenKE->>ResourceDB: Generate knowledge embeddings
    ResourceDB->>KPlugin: Load embeddings
    KPlugin->>BERT: Inject knowledge
    BERT->>Application: Enhanced model performance
    Note over Application: Up to 8% improvement on question answering
```

Sources: [README.md:166-168]()

## Best Practices

Based on the examples provided in the OpenKE repository, here are some best practices for using OpenKE:

1. **Model Selection**: Choose the appropriate model based on your knowledge graph structure and task requirements.
   - Translation-based models (TransE, TransH, TransR) are suitable for hierarchical and compositional relations
   - Complex space models (RotatE, ComplEx, HolE) often achieve better performance on standard benchmarks
   - Bilinear models (DistMult, SimplE, Analogy) are more computationally efficient

2. **Hyperparameter Selection**:
   - Use larger embedding dimensions (e.g., 1024) for complex datasets
   - Apply adversarial training for improved performance
   - Adjust regularization rate based on model complexity and dataset size

3. **Evaluation Strategy**:
   - Use link prediction with filtering to get accurate performance metrics
   - Consider type constraints for large-scale knowledge graphs
   - Compare multiple metrics (Hits@10, Hits@3, Hits@1, MRR) for comprehensive evaluation

Sources: [README.md:47-76](), [examples/train_rotate_WN18RR_adv.py](), [examples/train_distmult_WN18RR.py]()

---

