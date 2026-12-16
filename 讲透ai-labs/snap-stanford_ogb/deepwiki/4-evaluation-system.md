<!-- source: DeepWiki mcp.deepwiki.com · repo snap-stanford/ogb · page 4 Evaluation System · fetched 2026-11-19 -->

# Evaluation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ogb/graphproppred/evaluate.py](ogb/graphproppred/evaluate.py)
- [ogb/linkproppred/evaluate.py](ogb/linkproppred/evaluate.py)
- [ogb/nodeproppred/evaluate.py](ogb/nodeproppred/evaluate.py)

</details>



The Open Graph Benchmark (OGB) Evaluation System provides standardized metrics and evaluation procedures for measuring the performance of machine learning models on graph-based tasks. This document describes the architecture, components, and usage of the evaluation system in OGB.

For information about specific datasets, see [Dataset System](#3).

## Overview

The OGB Evaluation System is designed to ensure fair and consistent evaluation across different graph machine learning tasks. It provides specialized evaluators for each task type (link, graph, and node property prediction), each with metrics appropriate for that task. The system supports inputs in both numpy array and PyTorch tensor formats.

```mermaid
graph TD
    subgraph "OGB Evaluation System"
        ES["Evaluation System"] --> LE["Link Property Prediction Evaluator"]
        ES --> GE["Graph Property Prediction Evaluator"]
        ES --> NE["Node Property Prediction Evaluator"]
        
        LE --> LM["Link Metrics<br>- Hits@K<br>- MRR<br>- ROC-AUC"]
        GE --> GM["Graph Metrics<br>- ROC-AUC<br>- AP<br>- RMSE<br>- Accuracy<br>- F1"]
        NE --> NM["Node Metrics<br>- ROC-AUC<br>- Accuracy"]
    end
    
    DS["Dataset System"] --> ES
    ES --> TR["Evaluation Results"]
```

Sources: [ogb/linkproppred/evaluate.py](), [ogb/graphproppred/evaluate.py](]), [ogb/nodeproppred/evaluate.py]()

## Architecture

The Evaluation System consists of three main evaluator classes, each implemented in its own file:

1. `Evaluator` in [ogb/linkproppred/evaluate.py]() - For link property prediction tasks
2. `Evaluator` in [ogb/graphproppred/evaluate.py]() - For graph property prediction tasks
3. `Evaluator` in [ogb/nodeproppred/evaluate.py]() - For node property prediction tasks

Each evaluator follows the same core workflow but implements task-specific metrics and handling.

```mermaid
flowchart TD
    A["Model Predictions"] --> B["Evaluator.eval()"]
    C["Ground Truth"] --> B
    B --> D["_parse_and_check_input()"]
    D --> E{"Task-specific<br>evaluation"}
    E --> F["Return<br>evaluation results"]
    
    subgraph "Evaluator Initialization"
        I["Dataset Name"] --> J["Evaluator.__init__()"]
        J --> K["Read metadata from<br>master.csv"]
        K --> L["Determine<br>evaluation metric"]
    end
```

Sources: [ogb/linkproppred/evaluate.py:12-26](), [ogb/graphproppred/evaluate.py:12-26](), [ogb/nodeproppred/evaluate.py:12-26]()

## Evaluator Classes

### Common Structure

All evaluator classes share a similar structure and workflow:

1. **Initialization**: Each evaluator is initialized with a dataset name and reads dataset-specific metadata from a `master.csv` file to determine the appropriate evaluation metric.

2. **Input Parsing**: The `_parse_and_check_input` method validates input formats and converts between numpy arrays and PyTorch tensors as needed.

3. **Evaluation**: The `eval` method directs inputs to the appropriate metric computation method based on the dataset's evaluation metric.

4. **Documentation Properties**: Properties like `expected_input_format` and `expected_output_format` provide documentation on how to use the evaluator.

### Specific Evaluators

#### Link Property Prediction Evaluator

| Method | Purpose |
|--------|---------|
| `_eval_hits` | Computes Hits@K metric |
| `_eval_mrr` | Computes Mean Reciprocal Rank |
| `_eval_rocauc` | Computes ROC-AUC score |

Sources: [ogb/linkproppred/evaluate.py:214-296]()

#### Graph Property Prediction Evaluator

| Method | Purpose |
|--------|---------|
| `_eval_rocauc` | Computes ROC-AUC score |
| `_eval_ap` | Computes Average Precision |
| `_eval_rmse` | Computes Root Mean Square Error |
| `_eval_acc` | Computes Accuracy |
| `_eval_F1` | Computes F1 score |

Sources: [ogb/graphproppred/evaluate.py:168-268]()

#### Node Property Prediction Evaluator

| Method | Purpose |
|--------|---------|
| `_eval_rocauc` | Computes ROC-AUC score |
| `_eval_acc` | Computes Accuracy |

Sources: [ogb/nodeproppred/evaluate.py:116-142]()

## Evaluation Metrics

The OGB Evaluation System provides various metrics appropriate for different graph learning tasks:

```mermaid
graph TD
    subgraph "Evaluation Metrics"
        EM["Evaluation Metrics"] --> Classification["Classification Metrics"]
        EM --> Ranking["Ranking Metrics"]
        EM --> Regression["Regression Metrics"]
        
        Classification --> ROCAUC["ROC-AUC"]
        Classification --> AP["Average Precision"]
        Classification --> ACC["Accuracy"]
        Classification --> F1["F1 Score"]
        
        Ranking --> HitsK["Hits@K"]
        Ranking --> MRR["Mean Reciprocal Rank"]
        
        Regression --> RMSE["Root Mean Square Error"]
    end
    
    subgraph "Task Types"
        TT["Task Types"] --> Link["Link Property Prediction"]
        TT --> Graph["Graph Property Prediction"]
        TT --> Node["Node Property Prediction"]
    end
    
    Link --> HitsK
    Link --> MRR
    Link --> ROCAUC
    
    Graph --> ROCAUC
    Graph --> AP
    Graph --> RMSE
    Graph --> ACC
    Graph --> F1
    
    Node --> ROCAUC
    Node --> ACC
```

Sources: [ogb/linkproppred/evaluate.py:147-160](), [ogb/graphproppred/evaluate.py:89-107](), [ogb/nodeproppred/evaluate.py:69-78]()

### Link Property Prediction Metrics

1. **Hits@K**: Measures whether the positive edges are ranked within the top K according to their predicted scores. It represents the percentage of positive edges that appear in the top K.

2. **Mean Reciprocal Rank (MRR)**: Computes the mean of the reciprocal ranks of the positive edges. The reciprocal rank is the multiplicative inverse of the rank of the first relevant edge.

3. **ROC-AUC**: Area under the Receiver Operating Characteristic curve, measuring the ability to distinguish between positive and negative edges.

### Graph Property Prediction Metrics

1. **ROC-AUC**: Area under the ROC curve for binary classification tasks.

2. **Average Precision (AP)**: Computes the average precision score.

3. **Root Mean Square Error (RMSE)**: Measures the root mean square error for regression tasks.

4. **Accuracy**: Percentage of correctly classified instances for classification tasks.

5. **F1 Score**: Harmonic mean of precision and recall for sequence prediction tasks.

### Node Property Prediction Metrics

1. **ROC-AUC**: Area under the ROC curve for binary classification tasks.

2. **Accuracy**: Percentage of correctly classified nodes.

## Usage Examples

### Link Property Prediction

```python
from ogb.linkproppred import Evaluator

# Initialize evaluator for a specific dataset
evaluator = Evaluator(name="ogbl-citation2")

# Prepare predictions and ground truth
y_pred_pos = model_predictions_for_positive_edges  # Shape: (num_edges,)
y_pred_neg = model_predictions_for_negative_edges  # Shape: (num_edges,)

# Create input dictionary
input_dict = {
    "y_pred_pos": y_pred_pos,
    "y_pred_neg": y_pred_neg
}

# Evaluate
result = evaluator.eval(input_dict)
hits_at_k = result[f"hits@{evaluator.K}"]
```

### Graph Property Prediction

```python
from ogb.graphproppred import Evaluator

# Initialize evaluator for a specific dataset
evaluator = Evaluator(name="ogbg-molhiv")

# Prepare predictions and ground truth
y_true = ground_truth_labels  # Shape: (num_graphs, num_tasks)
y_pred = model_predictions  # Shape: (num_graphs, num_tasks)

# Create input dictionary
input_dict = {
    "y_true": y_true,
    "y_pred": y_pred
}

# Evaluate
result = evaluator.eval(input_dict)
rocauc = result["rocauc"]
```

### Node Property Prediction

```python
from ogb.nodeproppred import Evaluator

# Initialize evaluator for a specific dataset
evaluator = Evaluator(name="ogbn-arxiv")

# Prepare predictions and ground truth
y_true = ground_truth_labels  # Shape: (num_nodes, num_tasks)
y_pred = model_predictions  # Shape: (num_nodes, num_tasks)

# Create input dictionary
input_dict = {
    "y_true": y_true,
    "y_pred": y_pred
}

# Evaluate
result = evaluator.eval(input_dict)
accuracy = result["acc"]
```

## Implementation Details

### Metadata Handling

All evaluators read from a task-specific `master.csv` file during initialization to determine the appropriate evaluation metric for a given dataset. This centralized approach ensures consistency and makes it easy to add new datasets.

```python
meta_info = pd.read_csv(os.path.join(os.path.dirname(__file__), 'master.csv'), 
                        index_col=0, keep_default_na=False)
self.eval_metric = meta_info[self.name]['eval metric']
```

Sources: [ogb/linkproppred/evaluate.py:17-25](), [ogb/graphproppred/evaluate.py:17-26](), [ogb/nodeproppred/evaluate.py:17-26]()

### Input Format Flexibility

The evaluation system supports both numpy arrays and PyTorch tensors as inputs, with automatic conversion between formats as needed:

```python
# converting to torch.Tensor to numpy on cpu
if torch is not None and isinstance(y_true, torch.Tensor):
    y_true = y_true.detach().cpu().numpy()

if torch is not None and isinstance(y_pred, torch.Tensor):
    y_pred = y_pred.detach().cpu().numpy()
```

Sources: [ogb/linkproppred/evaluate.py:47-72](), [ogb/graphproppred/evaluate.py:42-49](), [ogb/nodeproppred/evaluate.py:43-49]()

### Special Handling for Missing Values

Some evaluators have special handling for missing values (NaN) in the data:

```python
# ignore nan values
is_labeled = y_true[:,i] == y_true[:,i]
rocauc_list.append(roc_auc_score(y_true[is_labeled,i], y_pred[is_labeled,i]))
```

Sources: [ogb/graphproppred/evaluate.py:178-180](), [ogb/nodeproppred/evaluate.py:126-127]()

## For More Information

- For details on Link Property Prediction Evaluation, see [Link Property Prediction Evaluation](#4.1)
- For details on Graph Property Prediction Evaluation, see [Graph Property Prediction Evaluation](#4.2)
- For details on Node Property Prediction Evaluation, see [Node Property Prediction Evaluation](#4.3)
- For information about the Dataset System, see [Dataset System](#3)

---

