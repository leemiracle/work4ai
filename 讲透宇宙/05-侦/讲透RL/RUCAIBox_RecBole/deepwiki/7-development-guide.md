<!-- source: DeepWiki mcp.deepwiki.com · repo RUCAIBox/RecBole · page 7 Development Guide · fetched 2026-11-13 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/python-package.yml](.github/workflows/python-package.yml)
- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [asset/framework.png](asset/framework.png)
- [conda/conda_release.sh](conda/conda_release.sh)
- [conda/meta.yaml](conda/meta.yaml)
- [docs/source/conf.py](docs/source/conf.py)
- [docs/source/developer_guide/customize_metrics.rst](docs/source/developer_guide/customize_metrics.rst)
- [docs/source/index.rst](docs/source/index.rst)
- [docs/source/user_guide/model_intro.rst](docs/source/user_guide/model_intro.rst)
- [docs/source/user_guide/usage/case_study.rst](docs/source/user_guide/usage/case_study.rst)
- [docs/source/user_guide/usage/save_and_load_data_and_model.rst](docs/source/user_guide/usage/save_and_load_data_and_model.rst)
- [recbole/__init__.py](recbole/__init__.py)
- [recbole/model/general_recommender/asymknn.py](recbole/model/general_recommender/asymknn.py)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)
- [tests/config/run.sh](tests/config/run.sh)

</details>



This guide is intended for developers who want to contribute to the RecBole framework. It provides information on the development environment setup, code structure, testing process, and guidelines for creating custom components. For specific information on the testing framework, see [Testing Framework](#7.1), and for detailed instructions on creating custom components, see [Creating Custom Components](#7.2).

## Setting Up the Development Environment

### Prerequisites

RecBole requires:
- Python 3.7 or later
- PyTorch 1.7.0 or later
- For GPU support: CUDA or cudatoolkit 9.2 or later (NVIDIA driver ≥ 396.26 for Linux or ≥ 397.44 for Windows 10)

### Installation for Development

```bash
git clone https://github.com/RUCAIBox/RecBole.git && cd RecBole
pip install -e . --verbose
```

This installs RecBole in development mode, allowing you to modify the code without reinstalling.

### Dependencies

The main dependencies are defined in the requirements file:

```
torch>=1.10.0
numpy>=1.17.2
scipy>=1.6.0
hyperopt==0.2.5
pandas>=1.3.0
tqdm>=4.48.2
scikit_learn>=0.23.2
pyyaml>=5.1.0
colorlog>=4.7.2
colorama>=0.4.4
tensorboard>=2.5.0
thop>=0.1.1.post2207130030
ray>=1.13.0, <=2.6.3
tabulate>=0.8.10
plotly>=4.0.0
texttable>=0.9.0
psutil>=5.9.0
```

Sources: [requirements.txt:1-17](), [setup.py:9-26]()

Some models require additional dependencies like `dgl`, `torch-scatter`, `xgboost`, `lightgbm`, and `faiss-cpu` as shown in the CI workflow.

Sources: [.github/workflows/python-package.yml:33-52]()

## Project Structure and Architecture

### Core Components Architecture

RecBole is organized into several interconnected components:

```mermaid
graph TD
    A["RecBole Framework"] --> B["Configuration System"]
    A --> C["Data Module"]
    A --> D["Model Module"]
    A --> E["Trainer Module"]
    A --> F["Evaluator Module"]
    A --> G["Quick Start Module"]
    A --> H["Hyperparameter Tuning"]
    
    B --> C
    B --> D
    B --> E
    B --> F
    
    C --> E
    D --> E
    
    E --> F
    
    G --> B
    G --> C
    G --> D
    G --> E
    G --> F
    
    H --> G

    subgraph "Data Flow"
        C --> C1["Dataset"]
        C1 --> C2["DataLoader"]
        C2 --> E
    end
    
    subgraph "Model Types"
        D --> D1["General Recommenders"]
        D --> D2["Sequential Recommenders"]
        D --> D3["Context-aware Recommenders"]
        D --> D4["Knowledge-based Recommenders"]
    end
```

Sources: [README.md:39-43]()

### Directory Structure

```
RecBole/
├── recbole/
│   ├── config/         # Configuration system
│   ├── data/           # Data loading and processing
│   ├── evaluator/      # Evaluation metrics and protocols
│   ├── model/          # Recommendation models
│   │   ├── general_recommender/
│   │   ├── sequential_recommender/
│   │   ├── context_aware_recommender/
│   │   └── knowledge_recommender/
│   ├── sampler/        # Sampling strategies
│   ├── trainer/        # Training utilities
│   └── utils/          # Utility functions
├── tests/              # Test cases
├── docs/               # Documentation
└── asset/              # Assets and resources
```

## Data Processing Pipeline

The following diagram illustrates how data flows through the system:

```mermaid
flowchart TD
    A["Raw Data Files"] --> B["Config"]
    B --> C["Dataset Creation"]
    C --> D["Data Loading"]
    D --> E["Data Preprocessing"]
    E --> F["Filtering"]
    F --> G["Dataset Splitting"]
    
    G --> H1["Train Dataset"]
    G --> H2["Validation Dataset"]
    G --> H3["Test Dataset"]
    
    H1 --> I1["Train Dataloader"]
    H2 --> I2["Validation Dataloader"]
    H3 --> I3["Test Dataloader"]
    
    I1 --> J["Negative Sampling"]
    I1 --> K["Batching"]
    
    I2 --> L["Full-Sort Evaluation"]
    I3 --> M["Full-Sort Evaluation"]
```

## Code Style and Conventions

RecBole uses the `black` formatter to enforce consistent code style. Before submitting a pull request, ensure your code passes the formatting check:

```bash
pip install black
black .
```

The CI pipeline includes a linting step with black, as seen in the GitHub workflow file.

Sources: [.github/workflows/python-package.yml:76-94]()

### Naming Conventions

- Class names: CamelCase (e.g., `BPR`, `LightGCN`)
- Function and method names: snake_case (e.g., `calculate_loss`, `forward`)
- Variable names: snake_case (e.g., `user_id`, `item_embedding`)
- Constants: UPPER_CASE (e.g., `USER_ID`, `ITEM_ID`)

## Contributing Process

### Pull Request Workflow

1. Fork the repository on GitHub
2. Clone your fork to your local machine
3. Create a new branch for your changes
4. Make your changes and ensure all tests pass
5. Commit your changes with a clear message
6. Push your changes to your fork
7. Submit a pull request to the main repository

RecBole expects all contributions to be discussed in the issue tracker and submitted through pull requests.

Sources: [README.md:285-291]()

### Issue Reporting

If you encounter a bug or have a suggestion, file an issue on the [GitHub issue tracker](https://github.com/RUCAIBox/RecBole/issues). Provide detailed information to help maintainers understand and address the issue.

## Creating Custom Components

RecBole is designed to be extensible. Here's how you can create custom components:

### Creating Custom Models

Extend one of the base recommender classes:
- `GeneralRecommender` for general recommendation models
- `SequentialRecommender` for sequential recommendation models
- `ContextRecommender` for context-aware recommendation models
- `KnowledgeRecommender` for knowledge-based recommendation models

Example implementation (simplified from AsymKNN):

```python
from recbole.model.abstract_recommender import GeneralRecommender
from recbole.utils import InputType, ModelType

class CustomModel(GeneralRecommender):
    input_type = InputType.POINTWISE
    type = ModelType.TRADITIONAL

    def __init__(self, config, dataset):
        super(CustomModel, self).__init__(config, dataset)
        # Initialize model parameters
        self.interaction_matrix = dataset.inter_matrix(form="csr").astype(np.float32)
        # Additional initialization code

    def forward(self, user, item):
        # Implement forward pass
        pass

    def calculate_loss(self, interaction):
        # Calculate and return loss
        return torch.nn.Parameter(torch.zeros(1))

    def predict(self, interaction):
        # Implement prediction logic for specific user-item pairs
        pass

    def full_sort_predict(self, interaction):
        # Implement prediction logic for all items for a user
        pass
```

Sources: [recbole/model/general_recommender/asymknn.py:134-251]()

### Creating Custom Metrics

RecBole allows you to define custom evaluation metrics by extending the `AbstractMetric` class:

```python
from recbole.evaluator.base_metric import AbstractMetric
from recbole.utils import EvaluatorType

class MyMetric(AbstractMetric):
    metric_type = EvaluatorType.RANKING
    metric_need = ['rec.items', 'data.num_items']
    smaller = True  # True if smaller values are better

    def __init__(self, config):
        super(MyMetric, self).__init__(config)

    def calculate_metric(self, dataobject):
        rec_items = dataobject.get('rec.items')
        # Add metric calculation logic
        return {'mymetric@10': result_value}
```

RecBole supports nine inputs for metrics:
- `rec.items`: K recommended items for each user
- `rec.topk`: Boolean matrix indicating the existence of recommended items in the test set
- `rec.meanrank`: Mean ranking of positive items for each user
- `rec.score`: Pure output score
- `data.num_items`: Number of items in dataset
- `data.num_users`: Number of users in dataset
- `data.count_items`: Interaction number of each item in training data
- `data.count_users`: Interaction number of each user in training data
- `data.label`: Pure label field of input data

Sources: [docs/source/developer_guide/customize_metrics.rst:1-94]()

## Hyperparameter Tuning

RecBole provides built-in support for hyperparameter tuning through the `HyperTuning` class.

1. Create a `hyper.test` file with the parameters to tune:
```
learning_rate loguniform -8, 0
embedding_size choice [64, 96, 128]
train_batch_size choice [512, 1024, 2048]
mlp_hidden_size choice ['[64, 64, 64]','[128, 128]']
```

2. Run the hyperparameter tuning script:
```bash
python run_hyper.py --model=BPR --dataset=ml-100k --config_files=test.yaml --params_file=hyper.test
```

Sources: [README.md:207-224]()

## Saving and Loading Models

RecBole provides functions to save and load trained models:

```python
# Save model during training (automatic with run_recbole)
from recbole.quick_start import run_recbole
run_recbole(model='BPR', dataset='ml-100k', save_dataset=True, save_dataloaders=True)

# Load saved model
from recbole.quick_start import load_data_and_model
config, model, dataset, train_data, valid_data, test_data = load_data_and_model(
    model_file='saved/BPR-Aug-21-2021_13-06-00.pth',
    dataset_file='saved/ml-100k-dataset.pth',
    dataloader_file='saved/ml-100k-for-BPR-dataloader.pth'
)
```

Sources: [docs/source/user_guide/usage/save_and_load_data_and_model.rst:1-67]()

## Case Study Tools

RecBole provides functions for case studies to analyze recommendations for specific users:

```python
from recbole.quick_start import load_data_and_model
from recbole.utils.case_study import full_sort_scores, full_sort_topk

# Load model
config, model, dataset, train_data, valid_data, test_data = load_data_and_model(
    model_file='saved/BPR-Aug-21-2021_13-06-00.pth',
)

# Convert external user IDs to internal IDs
uid_series = dataset.token2id(dataset.uid_field, ['196', '186'])

# Get scores for all items
scores = full_sort_scores(uid_series, model, test_data, device=config['device'])

# Get top-k items
topk_score, topk_iid_list = full_sort_topk(uid_series, model, test_data, k=10, device=config['device'])

# Convert internal item IDs to external IDs
external_item_list = dataset.id2token(dataset.iid_field, topk_iid_list.cpu())
```

Sources: [docs/source/user_guide/usage/case_study.rst:1-82]()

## Training and Evaluation Process

The following sequence diagram illustrates the training and evaluation process:

```mermaid
sequenceDiagram
    participant Config
    participant Dataset
    participant DataLoader
    participant Model
    participant Trainer
    participant Evaluator
    participant HyperTuning
    
    Config->>Dataset: Configure dataset parameters
    Dataset->>DataLoader: Create dataloaders
    Config->>Model: Initialize model with parameters
    Config->>Trainer: Configure training process
    
    Trainer->>Model: Train model
    loop For each epoch
        Trainer->>DataLoader: Get batch
        DataLoader->>Trainer: Return batch data
        Trainer->>Model: Forward pass
        Model->>Trainer: Return predictions
        Trainer->>Model: Calculate loss
        Model->>Trainer: Return loss
        Trainer->>Model: Backward pass & update
        
        alt Evaluation Step
            Trainer->>Evaluator: Evaluate on validation set
            Evaluator->>Trainer: Return metrics
            Trainer->>Trainer: Early stopping check
        end
    end
    
    Trainer->>Evaluator: Final evaluation on test set
    Evaluator->>Trainer: Return final metrics
    
    alt Hyperparameter Tuning
        HyperTuning->>Config: Update hyperparameters
        HyperTuning->>Trainer: Run training with new config
        Trainer->>HyperTuning: Return validation metrics
        HyperTuning->>HyperTuning: Select best parameters
    end
```

## Versioning and Release Process

RecBole follows semantic versioning, with the version specified in multiple places:

```python
# In recbole/__init__.py
__version__ = "1.2.1"
```

```python
# In setup.py
setup(
    name="recbole",
    version="1.2.1",  # please remember to edit recbole/__init__.py in response, once updating the version
    # ...
)
```

Sources: [recbole/__init__.py:5](), [setup.py:54]()

When updating the version number, make sure to update it in both files as noted in the comment.

The release process involves:
1. Updates to code and documentation
2. Version number updates
3. PyPI package release via `setup.py`
4. Conda package release via `conda/meta.yaml` and `conda/conda_release.sh`

Sources: [conda/meta.yaml:1-4](), [conda/conda_release.sh:1-11]()

## Summary

This development guide provides an overview of how to contribute to RecBole. By following these guidelines, you can ensure that your contributions align with the project's standards and goals. For more detailed information on specific aspects of development, refer to the Testing Framework and Creating Custom Components pages.

---

