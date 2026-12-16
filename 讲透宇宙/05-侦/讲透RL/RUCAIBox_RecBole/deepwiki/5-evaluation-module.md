<!-- source: DeepWiki mcp.deepwiki.com · repo RUCAIBox/RecBole · page 5 Evaluation Module · fetched 2026-11-13 -->

# Evaluation Module

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [recbole/config/configurator.py](recbole/config/configurator.py)
- [recbole/data/dataloader/abstract_dataloader.py](recbole/data/dataloader/abstract_dataloader.py)
- [recbole/data/dataloader/general_dataloader.py](recbole/data/dataloader/general_dataloader.py)
- [recbole/data/dataloader/knowledge_dataloader.py](recbole/data/dataloader/knowledge_dataloader.py)
- [recbole/data/dataloader/user_dataloader.py](recbole/data/dataloader/user_dataloader.py)
- [recbole/data/dataset/dataset.py](recbole/data/dataset/dataset.py)
- [recbole/data/dataset/kg_dataset.py](recbole/data/dataset/kg_dataset.py)
- [recbole/data/dataset/sequential_dataset.py](recbole/data/dataset/sequential_dataset.py)
- [recbole/data/interaction.py](recbole/data/interaction.py)
- [recbole/data/utils.py](recbole/data/utils.py)
- [recbole/evaluator/__init__.py](recbole/evaluator/__init__.py)
- [recbole/evaluator/base_metric.py](recbole/evaluator/base_metric.py)
- [recbole/evaluator/collector.py](recbole/evaluator/collector.py)
- [recbole/evaluator/evaluator.py](recbole/evaluator/evaluator.py)
- [recbole/evaluator/metrics.py](recbole/evaluator/metrics.py)
- [recbole/evaluator/register.py](recbole/evaluator/register.py)
- [recbole/evaluator/utils.py](recbole/evaluator/utils.py)
- [recbole/properties/overall.yaml](recbole/properties/overall.yaml)
- [recbole/sampler/sampler.py](recbole/sampler/sampler.py)
- [recbole/trainer/trainer.py](recbole/trainer/trainer.py)
- [recbole/utils/case_study.py](recbole/utils/case_study.py)
- [tests/metrics/test_loss_metrics.py](tests/metrics/test_loss_metrics.py)
- [tests/metrics/test_topk_metrics.py](tests/metrics/test_topk_metrics.py)

</details>



The Evaluation Module in RecBole is responsible for assessing the performance of recommendation models. It provides a comprehensive set of evaluation metrics, a flexible data collection system, and an extensible architecture to support various recommendation scenarios. This page explains the components, workflow, and configuration options of the evaluation module.

## Overview of the Evaluation Architecture

The evaluation module in RecBole consists of several interconnected components that work together to perform model evaluation:

```mermaid
graph TD
    subgraph "Evaluation Module"
        A["Evaluator"] --> B["Metrics"]
        A --> C["Collector"]
        C --> D["DataStruct"]
        E["Register"] --> C
        B --> F["TopkMetric"]
        B --> G["LossMetric"]
        F --> F1["Hit, NDCG, Recall, etc."]
        G --> G1["RMSE, MAE, AUC, etc."]
    end
    
    T["Trainer"] --> A
    M["Model"] --> C
    DL["DataLoader"] --> C
```

The architecture consists of:

1. **Evaluator**: Orchestrates the evaluation process
2. **Collector**: Gathers necessary data from model and dataloader
3. **Register**: Determines what data needs to be collected based on metrics
4. **DataStruct**: Stores collected data for metric calculation
5. **Metrics**: Implements different evaluation metrics

Sources: [recbole/evaluator/evaluator.py:16-41](), [recbole/evaluator/collector.py:61-242](), [recbole/evaluator/register.py:68-94](), [recbole/evaluator/base_metric.py:19-42]()

## Evaluation Workflow

The following diagram illustrates the workflow of the evaluation process in RecBole:

```mermaid
sequenceDiagram
    participant Trainer
    participant Evaluator
    participant Collector
    participant Model
    participant Dataloader
    
    Trainer->>Collector: eval_collector.data_collect(train_data)
    Note over Collector: Collect general dataset info
    
    Trainer->>+Evaluator: evaluate(eval_data)
    Evaluator->>+Model: Set to eval mode
    Model-->>-Evaluator: Ready for evaluation
    
    loop For each batch in eval_data
        Evaluator->>+Dataloader: Get batch
        Dataloader-->>-Evaluator: Return batch data
        Evaluator->>+Model: Predict
        Model-->>-Evaluator: Return scores
        Evaluator->>Collector: eval_batch_collect(scores, interaction)
        Note over Collector: Collect batch evaluation data
    end
    
    Evaluator->>Collector: model_collect(model)
    Collector->>Evaluator: Return data_struct
    Evaluator->>Evaluator: Calculate metrics
    Evaluator-->>-Trainer: Return evaluation results
```

During evaluation:

1. The `Trainer` calls the `evaluate` method
2. The `Evaluator` collects predictions from the model for each batch
3. The `Collector` gathers necessary data for metric calculation
4. The `Evaluator` calculates metrics using the collected data
5. Results are returned to the `Trainer`

Sources: [recbole/trainer/trainer.py:562-630](), [recbole/evaluator/evaluator.py:27-41](), [recbole/evaluator/collector.py:79-242]()

## Key Components

### Evaluator

The `Evaluator` class is the central component that orchestrates the evaluation process. It takes a configuration object specifying which metrics to calculate and calculates these metrics using the data collected by the `Collector`.

```python
# Creating an evaluator
evaluator = Evaluator(config)

# Evaluating model performance
results = evaluator.evaluate(data_object)
```

The `evaluate` method returns an ordered dictionary of metric values, such as `{'hit@10': 0.3153, 'ndcg@10': 0.1561}`.

Sources: [recbole/evaluator/evaluator.py:16-41]()

### Collector

The `Collector` is responsible for collecting data needed for evaluation metrics. It interfaces with the model, dataset, and dataloader to gather necessary information, which is stored in a `DataStruct` object.

```mermaid
graph TD
    subgraph "Collector"
        A1["data_collect()"] --> D1
        A2["eval_batch_collect()"] --> D1
        A3["model_collect()"] --> D1
        A4["get_data_struct()"] --> D1
    end
    
    D1["DataStruct"] --> |"Contains"| D2["rec.items"]
    D1 --> |"Contains"| D3["rec.topk"]
    D1 --> |"Contains"| D4["rec.meanrank"]
    D1 --> |"Contains"| D5["rec.score"]
    D1 --> |"Contains"| D6["data.label"]
    
    R["Register"] --> |"Determines what to collect"| A1
    R --> |"Determines what to collect"| A2
    R --> |"Determines what to collect"| A3
```

The `Collector`:
- Collects dataset information through `data_collect`
- Collects batch evaluation data through `eval_batch_collect`
- Collects model-related data through `model_collect`
- Provides the collected data through `get_data_struct`

Sources: [recbole/evaluator/collector.py:61-242]()

### Register

The `Register` class determines what data needs to be collected based on the metrics being used. It tracks "metric needs" - required data for each metric - and informs the `Collector` what to collect.

```python
# Example of metric needs
metrics_dict = {
    'hit': ['rec.topk'],
    'ndcg': ['rec.topk', 'rec.meanrank'],
    'auc': ['rec.score', 'data.label']
}
```

Sources: [recbole/evaluator/register.py:68-94]()

### Metrics

RecBole's evaluation module implements various metrics for evaluating recommendation models, categorized into:

1. **TopK Metrics**: Evaluate ranking performance
2. **Loss Metrics**: Evaluate prediction accuracy

#### TopK Metrics

TopK metrics evaluate the quality of the top-K recommendations:

| Metric | Description | Formula |
|--------|-------------|---------|
| Hit | Whether at least one relevant item appears in the top-K list | $\mathrm{HR@K} = \frac{1}{\|U\|}\sum_{u \in U} \delta(\hat{R}(u) \cap R(u) \neq \emptyset)$ |
| NDCG | Normalized Discounted Cumulative Gain | $\mathrm{NDCG@K} = \frac{1}{\|U\|}\sum_{u \in U} \frac{\sum_{i=1}^{K} \delta(i \in R(u)) / \log_2(i+1)}{\sum_{i=1}^{\min(|R(u)|, K)} 1 / \log_2(i+1)}$ |
| MRR | Mean Reciprocal Rank | $\mathrm{MRR@K} = \frac{1}{\|U\|}\sum_{u \in U} \frac{1}{\min\{rank_u, K\}}$ |
| Precision | Proportion of relevant items among the top-K items | $\mathrm{Precision@K} = \frac{1}{\|U\|}\sum_{u \in U} \frac{\|\hat{R}(u) \cap R(u)\|}{K}$ |
| Recall | Proportion of relevant items that are recommended | $\mathrm{Recall@K} = \frac{1}{\|U\|}\sum_{u \in U} \frac{\|\hat{R}(u) \cap R(u)\|}{|R(u)|}$ |
| MAP | Mean Average Precision | $\mathrm{MAP@K} = \frac{1}{\|U\|}\sum_{u \in U} \frac{\sum_{j=1}^{K} P(j) \times rel(j)}{\min(|R(u)|, K)}$ |

#### Loss Metrics

Loss metrics evaluate the accuracy of predicted scores:

| Metric | Description | Formula |
|--------|-------------|---------|
| RMSE | Root Mean Square Error | $\mathrm{RMSE} = \sqrt{\frac{1}{|S|} \sum_{(u, i) \in S}(\hat{r}_{ui}-r_{ui})^{2}}$ |
| MAE | Mean Absolute Error | $\mathrm{MAE} = \frac{1}{|S|} \sum_{(u, i) \in S}|\hat{r}_{ui}-r_{ui}|$ |
| AUC | Area Under the ROC Curve | Area under the curve of TPR vs. FPR |
| LogLoss | Logarithmic Loss | $\mathrm{LogLoss} = -\frac{1}{|S|} \sum_{(u, i) \in S} (r_{ui} \log(\hat{r}_{ui}) + (1 - r_{ui}) \log(1 - \hat{r}_{ui}))$ |

Sources: [recbole/evaluator/metrics.py:39-428](), [recbole/evaluator/base_metric.py:44-117]()

## Evaluation Data Processing

The evaluation module processes two types of evaluation data:

1. **Full-sort evaluation**: Ranks all items for each user
2. **Negative sampling evaluation**: Evaluates only on a subset of negative items

```mermaid
graph TD
    subgraph "Evaluation Dataloader"
        A["FullSortEvalDataLoader"] --> B["Evaluates all items"]
        C["NegSampleEvalDataLoader"] --> D["Evaluates sampled negatives"]
    end
    
    E["Trainer._full_sort_batch_eval()"] --> A
    F["Trainer._neg_sample_batch_eval()"] --> C
    
    A --> G["Collector.eval_batch_collect()"]
    C --> G
    
    G --> H["DataStruct"]
    H --> I["Evaluator.evaluate()"]
```

The process for full-sort evaluation:
1. For each user, compute scores for all items
2. Mask items that the user has interacted with
3. Rank items based on scores
4. Calculate metrics based on the ranks

The process for negative sampling evaluation:
1. For each positive interaction, sample negative items
2. Compute scores for both positive and negative items
3. Rank items based on scores
4. Calculate metrics based on the ranks

Sources: [recbole/data/dataloader/general_dataloader.py:184-288](), [recbole/trainer/trainer.py:521-560]()

## Evaluation Configuration

The evaluation module can be configured through the RecBole config system. Key configuration parameters include:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `metrics` | List of metrics to compute | `["Recall", "MRR", "NDCG", "Hit", "Precision"]` |
| `topk` | List of K values for TopK metrics | `[10]` |
| `valid_metric` | Metric used for early stopping | `MRR@10` |
| `eval_args` | Evaluation settings (split, mode, etc.) | See below |
| `metric_decimal_place` | Decimal precision for metrics | `4` |

Example configuration:

```yaml
# Metrics
metrics: ["Recall", "NDCG", "Hit"]
topk: [5, 10, 20]
valid_metric: NDCG@10

# Evaluation args
eval_args:
  split: {'RS': [0.8, 0.1, 0.1]}  # Random Split 80%, 10%, 10%
  order: RO  # Random Order
  group_by: user
  mode: {'valid': 'full', 'test': 'full'}  # Full-sort evaluation
```

The `eval_args.mode` parameter determines the evaluation mode:
- `full`: Full-sort evaluation (rank all items)
- `uni100`: Uniform negative sampling with 100 negative samples
- `pop100`: Popularity-based negative sampling with 100 negative samples

Sources: [recbole/properties/overall.yaml:40-52](), [recbole/config/configurator.py:440-567]()

## Integration with Training

The evaluation module is integrated with the training process in the `Trainer` class. During training, the model is periodically evaluated on the validation set, and early stopping is applied based on the validation metric.

```python
# Simplified evaluation flow in Trainer
def _valid_epoch(self, valid_data):
    valid_result = self.evaluate(valid_data, load_best_model=False)
    valid_score = calculate_valid_score(valid_result, self.valid_metric)
    return valid_score, valid_result

def fit(self, train_data, valid_data=None):
    for epoch_idx in range(self.epochs):
        # Training
        train_loss = self._train_epoch(train_data)
        
        # Evaluation
        if (epoch_idx + 1) % self.eval_step == 0:
            valid_score, valid_result = self._valid_epoch(valid_data)
            
            # Early stopping
            self.best_valid_score, self.cur_step, stop_flag, update_flag = early_stopping(
                valid_score, self.best_valid_score, self.cur_step,
                max_step=self.stopping_step, bigger=self.valid_metric_bigger
            )
            
            # Save best model
            if update_flag:
                self._save_checkpoint(epoch_idx)
                self.best_valid_result = valid_result
            
            # Stop training if early stopping criterion is met
            if stop_flag:
                break
```

Sources: [recbole/trainer/trainer.py:272-288](), [recbole/trainer/trainer.py:404-519]()

## Example Usage

Here's a simple example of using the evaluation module to evaluate a model:

```python
# Initialize config, dataset, model
config = Config('BPR', 'ml-100k')
dataset = create_dataset(config)
train_data, valid_data, test_data = data_preparation(config, dataset)
model = BPR(config, train_data.dataset).to(config['device'])

# Train model
trainer = Trainer(config, model)
trainer.fit(train_data, valid_data)

# Evaluate on test set
test_result = trainer.evaluate(test_data)
print(test_result)
# Output: {'recall@10': 0.2513, 'mrr@10': 0.1234, 'ndcg@10': 0.1342, 'hit@10': 0.6532, 'precision@10': 0.0513}
```

## Advanced Features

### Significance Testing

RecBole supports statistical significance testing to compare different models using the `recbole.evaluator.significance_testing` module. This can be used to determine if the performance difference between two models is statistically significant.

### Custom Metrics

RecBole allows you to implement custom evaluation metrics by extending the `AbstractMetric`, `TopkMetric`, or `LossMetric` classes. A custom metric must implement the `calculate_metric` method and specify its `metric_need` and `metric_type` attributes.

Example of a custom metric:

```python
from recbole.evaluator.base_metric import TopkMetric
from recbole.utils import EvaluatorType

class CustomMetric(TopkMetric):
    metric_type = EvaluatorType.RANKING
    metric_need = ["rec.topk"]
    
    def __init__(self, config):
        super().__init__(config)
    
    def calculate_metric(self, dataobject):
        pos_index, _ = self.used_info(dataobject)
        result = self.metric_info(pos_index)
        metric_dict = self.topk_result("custom", result)
        return metric_dict
    
    def metric_info(self, pos_index):
        # Custom metric calculation
        result = pos_index.sum(axis=1) / pos_index.shape[1]
        return result
```

## Conclusion

The Evaluation Module in RecBole provides a comprehensive and flexible framework for evaluating recommendation models. It supports various metrics, evaluation protocols, and can be easily configured to suit different recommendation scenarios. The modular design allows for easy extension with custom metrics and evaluation protocols.

---

