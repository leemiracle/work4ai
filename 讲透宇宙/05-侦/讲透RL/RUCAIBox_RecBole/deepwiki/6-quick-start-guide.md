<!-- source: DeepWiki mcp.deepwiki.com · repo RUCAIBox/RecBole · page 6 Quick Start Guide · fetched 2026-11-13 -->

# Quick Start Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [asset/framework.png](asset/framework.png)
- [conda/conda_release.sh](conda/conda_release.sh)
- [conda/meta.yaml](conda/meta.yaml)
- [docs/source/conf.py](docs/source/conf.py)
- [docs/source/index.rst](docs/source/index.rst)
- [docs/source/user_guide/model_intro.rst](docs/source/user_guide/model_intro.rst)
- [recbole/__init__.py](recbole/__init__.py)
- [recbole/model/general_recommender/asymknn.py](recbole/model/general_recommender/asymknn.py)
- [recbole/quick_start/quick_start.py](recbole/quick_start/quick_start.py)
- [recbole/trainer/hyper_tuning.py](recbole/trainer/hyper_tuning.py)
- [recbole/utils/__init__.py](recbole/utils/__init__.py)
- [recbole/utils/logger.py](recbole/utils/logger.py)
- [recbole/utils/utils.py](recbole/utils/utils.py)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



This guide provides a step-by-step introduction to using RecBole, a unified, comprehensive, and efficient recommendation system framework built on PyTorch. You'll learn how to install RecBole, run recommendation models, customize configurations, and tune hyperparameters. For detailed information about specific models, please refer to the [Model Module](#3) section, and for dataset configuration details, see the [Dataset Configuration](#2.4) section.

## Installation

RecBole works with Linux, Windows 10, and macOS X, and requires Python 3.7 or later and PyTorch 1.7.0 or later. For GPU support, CUDA or cudatoolkit version 9.2 or later is required.

There are three ways to install RecBole:

```bash
# From conda
conda install -c aibox recbole

# From pip
pip install recbole

# From source
git clone https://github.com/RUCAIBox/RecBole.git && cd RecBole
pip install -e . --verbose
```

Sources: [README.md:117-145](), [requirements.txt:1-17]()

## RecBole Architecture and Quick Start Module

The following diagram shows how the Quick Start module fits within the RecBole architecture:

```mermaid
graph TD
    A["Quick Start Module\nrun_recbole()"] --> B["Config Module\nConfig()"]
    A --> C["Data Module\ncreate_dataset(),\ndata_preparation()"]
    A --> D["Model Module\nget_model()"]
    A --> E["Trainer Module\nget_trainer()"]
    A --> F["Evaluator Module\ntrainer.evaluate()"]
    
    B --> C
    B --> D
    B --> E
    B --> F
    
    C --> E
    D --> E
    E --> F
    
    subgraph "Data Flow"
        C --> C1["Dataset Creation"]
        C1 --> C2["DataLoader Generation"]
        C2 --> E
    end
    
    subgraph "Model Types"
        D --> D1["General Recommenders"]
        D --> D2["Sequential Recommenders"]
        D --> D3["Context-aware Recommenders"]
        D --> D4["Knowledge-based Recommenders"]
    end
```

Sources: [recbole/quick_start/quick_start.py:95-179](), [recbole/utils/utils.py:55-85]()

## Basic Usage

The simplest way to start with RecBole is to use the provided script:

```bash
python run_recbole.py
```

This script runs the BPR model on the ml-100k dataset with default configurations. The typical output looks like:

```
INFO ml-100k
The number of users: 944
Average actions of users: 106.04453870625663
The number of items: 1683
Average actions of items: 59.45303210463734
The number of inters: 100000
The sparsity of the dataset: 93.70575143257098%

INFO Evaluation Settings:
Group by user_id
Ordering: {'strategy': 'shuffle'}
Splitting: {'strategy': 'by_ratio', 'ratios': [0.8, 0.1, 0.1]}
Negative Sampling: {'strategy': 'full', 'distribution': 'uniform'}

INFO BPRMF(
    (user_embedding): Embedding(944, 64)
    (item_embedding): Embedding(1683, 64)
    (loss): BPRLoss()
)
Trainable parameters: 168128

INFO epoch 0 training [time: 0.27s, train loss: 27.7231]
INFO epoch 0 evaluating [time: 0.12s, valid_score: 0.021900]
INFO valid result:
recall@10: 0.0073  mrr@10: 0.0219  ndcg@10: 0.0093  hit@10: 0.0795  precision@10: 0.0088

...

INFO best valid result:
recall@10: 0.2169  mrr@10: 0.4005  ndcg@10: 0.235  hit@10: 0.7582  precision@10: 0.1598
INFO test result:
recall@10: 0.2368  mrr@10: 0.4519  ndcg@10: 0.2768  hit@10: 0.7614  precision@10: 0.1901
```

Sources: [README.md:147-192]()

## Quick Start Execution Flow

The following sequence diagram illustrates the detailed execution flow of the `run_recbole` function:

```mermaid
sequenceDiagram
    participant User
    participant QS as "run_recbole()"
    participant Config
    participant Logger as "init_logger()"
    participant Dataset as "create_dataset()"
    participant DataPrep as "data_preparation()"
    participant Model as "get_model()"
    participant Trainer as "get_trainer()"
    participant Transform as "construct_transform()"
    
    User->>QS: model, dataset, config_files, config_dict
    QS->>Config: Initialize(model, dataset, config_files, config_dict)
    QS->>Logger: Initialize logging
    QS->>Dataset: create_dataset(config)
    Dataset-->>QS: Return dataset
    QS->>DataPrep: data_preparation(config, dataset)
    DataPrep-->>QS: train_data, valid_data, test_data
    QS->>Model: get_model(), initialize
    Model-->>QS: Return model
    QS->>Transform: construct_transform(config)
    QS->>Trainer: get_trainer(), initialize
    Trainer-->>QS: Return trainer
    QS->>Trainer: fit(train_data, valid_data)
    Trainer-->>QS: best_valid_score, best_valid_result
    QS->>Trainer: evaluate(test_data)
    Trainer-->>QS: test_result
    QS-->>User: Return results
```

Sources: [recbole/quick_start/quick_start.py:95-179]()

## Customizing Model Execution

### Changing Parameters

To modify model parameters, add them as command line arguments:

```bash
python run_recbole.py --learning_rate=0.0001 --embedding_size=128
```

### Changing the Model

To use a different recommendation model, specify it with the `--model` parameter:

```bash
python run_recbole.py --model=NeuMF
```

RecBole implements 94 recommendation models across four categories:
- **General Recommendation**: BPR, EASE, LightGCN, NeuMF, etc.
- **Sequential Recommendation**: BERT4Rec, SASRec, GRU4Rec, etc.
- **Context-aware Recommendation**: FM, DeepFM, xDeepFM, DCN, etc.
- **Knowledge-based Recommendation**: KGAT, KGNNLS, RippleNet, etc.

### Using Different Datasets

To use a different dataset, specify it with the `--dataset` parameter:

```bash
python run_recbole.py --dataset=amazon-books
```

RecBole supports 44 benchmark recommendation datasets that are automatically downloaded when first used.

Sources: [README.md:193-205](), [docs/source/model_intro.rst:1-141]()

## Hyperparameter Tuning

RecBole provides integrated hyperparameter tuning functionality. The following diagram illustrates the hyperparameter tuning workflow and components:

```mermaid
flowchart TD
    A["HyperTuning Class"] --> B["objective_function()"]
    A --> C["run() Method"]
    C --> D["trial() Method"]
    D --> B
    D --> L["Objective Tracking"]
    
    E["hyper.test File"] --> F["_build_space_from_file()"]
    F --> A
    
    G["params_dict"] --> H["_build_space_from_dict()"]
    H --> A
    
    A --> I["hyperopt.fmin()"]
    I --> J["Search Algorithm\n(exhaustive, random, bayes)"]
    I --> K["early_stop_fn"]
    
    B --> N["run_recbole()"]
    N --> O["Config"]
    N --> P["Dataset"]
    N --> Q["Model"]
    N --> R["Trainer"]
    R --> S["Evaluation"]
    
    L --> T["export_result()"]
    L --> U["plot_hyper()"]
```

Sources: [recbole/trainer/hyper_tuning.py:158-421](), [recbole/quick_start/quick_start.py:196-230]()

### Creating a Hyperparameter Search Space

Create a file (e.g., `hyper.test`) with the following format:

```
learning_rate loguniform -8, 0
embedding_size choice [64, 96, 128]
train_batch_size choice [512, 1024, 2048]
mlp_hidden_size choice ['[64, 64, 64]','[128, 128]']
```

The supported search space types include:
- `loguniform`: Parameters follow a uniform distribution, randomly taking values from e^{low} to e^{high}
- `choice`: Parameters take discrete values from the specified list
- `uniform`: Parameters follow a uniform distribution between low and high
- `quniform`: Parameters follow a uniform distribution between low and high, rounded to multiples of q

Sources: [README.md:207-211](), [recbole/trainer/hyper_tuning.py:223-254]()

### Running Hyperparameter Tuning

Execute hyperparameter tuning with:

```bash
python run_hyper.py --model=BPR --dataset=ml-100k --config_files=test.yaml --params_file=hyper.test
```

The output will look like:

```
running parameters:                                                                                                                    
{'embedding_size': 64, 'learning_rate': 0.005947474154838498, 'mlp_hidden_size': '[64,64,64]', 'train_batch_size': 512}                
  0%|                                                                                           | 0/18 [00:00<?, ?trial/s, best loss=?]
```

Sources: [README.md:220-211](), [recbole/trainer/hyper_tuning.py:409-421]()

## Loading Saved Models

To load a previously trained model for evaluation or inference, use the `load_data_and_model` function:

```python
from recbole.quick_start import load_data_and_model

config, model, dataset, train_data, valid_data, test_data = load_data_and_model('saved/BPR-ml-100k-100.pth')
```

This function returns:
- `config`: The configuration object with parameter information
- `model`: The loaded model
- `dataset`: The filtered dataset
- `train_data`, `valid_data`, `test_data`: DataLoaders for training, validation, and testing

Sources: [recbole/quick_start/quick_start.py:233-266]()

## API Reference

### run

```python
def run(model, dataset, config_file_list=None, config_dict=None, saved=True, nproc=1, 
        world_size=-1, ip="localhost", port="5678", group_offset=0):
    """
    High-level function to run a model on a dataset. Supports both single-process 
    and multi-process execution.
    """
```

### run_recbole

```python
def run_recbole(model=None, dataset=None, config_file_list=None, config_dict=None, saved=True, queue=None):
    """
    A fast running API that includes the complete process of training and testing a model 
    on a specified dataset.
    
    Args:
        model (str): Model name
        dataset (str): Dataset name
        config_file_list (list): Config files used to modify experiment parameters
        config_dict (dict): Parameters dictionary used to modify experiment parameters
        saved (bool): Whether to save the model
        queue: Queue for multi-processing results
        
    Returns:
        dict: Results including best_valid_score, best_valid_result, test_result
    """
```

### load_data_and_model

```python
def load_data_and_model(model_file):
    """
    Load filtered dataset, split dataloaders and saved model.
    
    Args:
        model_file (str): The path of saved model file.
        
    Returns:
        tuple: (config, model, dataset, train_data, valid_data, test_data)
    """
```

Sources: [recbole/quick_start/quick_start.py:39-92](), [recbole/quick_start/quick_start.py:95-179](), [recbole/quick_start/quick_start.py:233-266]()

## Conclusion

This Quick Start Guide provides the essential information to begin using RecBole for recommendation tasks. By following this guide, you can:

1. Install RecBole and its dependencies
2. Run pre-implemented recommendation models on datasets
3. Customize the training process by modifying models and parameters
4. Perform hyperparameter tuning to optimize model performance
5. Load saved models for evaluation or inference

For more detailed information about specific components of RecBole, refer to the corresponding sections in the documentation.

Sources: [README.md:25-43]()

---

