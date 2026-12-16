<!-- source: DeepWiki mcp.deepwiki.com · repo google/trax · extra page Metrics and Loss Layers · fetched 2026-11-17 -->

# Metrics and Loss Layers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [trax/layers/__init__.py](trax/layers/__init__.py)
- [trax/layers/metrics.py](trax/layers/metrics.py)
- [trax/layers/metrics_test.py](trax/layers/metrics_test.py)

</details>



Metrics and Loss Layers in Trax provide functionality for measuring model performance and computing loss functions for training. These layers serve as the bridge between model predictions and target values, enabling both evaluation of model accuracy and calculation of gradients for optimization during training.

## Core Concepts

Metric layers in Trax compute scalar values from two or three ndarray inputs:

1. **Model outputs**: Batch of predicted values (typically vectors)
2. **Targets**: Batch of target values (e.g., categories or vectors)
3. **Weights** (optional): Float values for uneven weighting of batch items

Most metric computations follow a common pattern:
1. Compare model output to target values (item-wise)
2. Apply a metric function to generate raw values
3. Combine these values into a single scalar for the batch using aggregation functions (sum, average, weighted-average)

```mermaid
flowchart LR
    subgraph "Metric Layer Input/Output Pattern"
        A["Model Outputs"] --> D["Comparison Function"]
        B["Target Values"] --> D
        C["Weights (optional)"] --> E["Aggregation Function"]
        D --> E
        E --> F["Scalar Output"]
    end
```

Sources: [trax/layers/metrics.py:16-45]()

## Accuracy Metrics

Trax provides several accuracy metrics for classification tasks:

### Category Accuracy Metrics

These metrics evaluate how well a model classifies categorical data:

- **CategoryAccuracy**: Measures the proportion of correctly predicted categories in a batch
- **WeightedCategoryAccuracy**: Like CategoryAccuracy, but with weighted importance for different samples

```mermaid
flowchart TD
    subgraph "Category Accuracy Computation"
        A["Model Outputs (logits)"] --> B["argmax"]
        B --> C["Compare with Targets"]
        C --> D["Count Correct Predictions"]
        D --> E["Divide by Total Count"]
        E --> F["Accuracy Score (0-1)"]
        
        G["Weights (optional)"] --> |"for weighted version"| D
    end
```

Sources: [trax/layers/metrics.py:55-80](), [trax/layers/metrics.py:168-198]()

### Sequence Accuracy Metrics

For tasks involving sequences (like text generation):

- **MaskedSequenceAccuracy**: Computes accuracy for sequences with optional masking for padding positions

```mermaid
flowchart TD
    subgraph "Masked Sequence Accuracy"
        A["Sequence of Predictions"] --> B["Apply argmax"]
        B --> C["Compare with Target Sequence"]
        C --> E["Mask Padding Positions"]
        E --> F["Sequence is Correct if All Valid Positions Match"]
        F --> G["Average Across Batch"]
    end
```

Sources: [trax/layers/metrics.py:317-359]()

## Loss Functions

Loss functions compute optimization targets for training. They generally measure the distance between predictions and targets.

### Cross-Entropy Losses

For classification tasks:

- **CategoryCrossEntropy**: Standard cross-entropy for multiclass classification
- **WeightedCategoryCrossEntropy**: Cross-entropy with sample weighting
- **BinaryCrossEntropy**: Cross-entropy for binary classification

```mermaid
flowchart TD
    subgraph "Cross-Entropy Loss Computation"
        A["Model Outputs (logits)"] --> B["Convert to Probability Distribution"]
        C["Target Categories"] --> D["Convert to One-Hot Vectors"]
        B --> E["Compute Cross-Entropy"]
        D --> E
        E --> F["Average Across Batch"]
        
        G["Label Smoothing (optional)"] --> D
        H["Weights (optional)"] --> |"for weighted version"| F
    end
```

Sources: [trax/layers/metrics.py:201-312]()

### Regression Losses

For predicting continuous values:

- **L2Loss**: Computes mean squared error between predictions and targets
- **SmoothL1Loss**: Huber loss that combines L1 and L2 losses for robustness to outliers

```mermaid
flowchart LR
    subgraph "L2 and Smooth L1 Loss"
        A["Model Outputs"] --> C["Compute Difference"]
        B["Target Values"] --> C
        C --> D["Square Difference (L2) or Smooth (Huber)"]
        D --> E["Apply Weights"]
        E --> F["Average"]
        F --> G["Loss Value"]
    end
```

Sources: [trax/layers/metrics.py:433-486]()

## Advanced Metrics

### F-Score Metrics

F-score metrics balance precision and recall:

- **MacroAveragedFScore**: F-score that treats all classes equally regardless of their frequency
- **WeightedFScore**: F-score weighted by class frequency

```mermaid
flowchart TD
    subgraph "F-Score Metrics"
        A["Model Outputs"] --> B["Extract Predictions (argmax)"]
        B --> C["Compute Precision and Recall per Category"]
        C --> D["Calculate F-Score"]
        D --> E["Average (Macro) or Weighted Average"]
        E --> F["Final F-Score"]
    end
```

Sources: [trax/layers/metrics.py:489-556]()

## Integration with Training System

Metrics and Loss Layers integrate with Trax's training system as follows:

```mermaid
flowchart TD
    subgraph "Training Pipeline"
        A["Model"] --> |"Forward Pass"| B["Model Outputs"]
        B --> |"Input to"| C["Loss Layer"]
        D["Target Data"] --> |"Input to"| C
        C --> |"Computed Loss"| E["Optimizer"]
        E --> |"Update Weights"| A
        
        B --> |"Input to"| F["Metric Layers"]
        D --> |"Input to"| F
        F --> G["Evaluation Metrics"]
    end
```

Loss layers typically appear in the definition of a `TrainTask`, while metric layers are used in both `TrainTask` and `EvalTask` configurations. The training system uses the scalar outputs from these layers to update model weights (for losses) and report performance (for metrics).

Sources: [trax/layers/metrics.py:16-45]()

## Layer Hierarchy and Types

The following table summarizes the key metrics and loss layers available in Trax:

| Layer Type | Purpose | Weighted Version | Key Parameters |
|------------|---------|------------------|----------------|
| CategoryAccuracy | Measures classification accuracy | WeightedCategoryAccuracy | None |
| MaskedSequenceAccuracy | Measures accuracy for sequence tasks | Built-in weighting | None |
| CategoryCrossEntropy | Loss for multiclass classification | WeightedCategoryCrossEntropy | label_smoothing |
| BinaryCrossEntropy | Loss for binary classification | N/A | None |
| L2Loss | Mean squared error for regression | Built-in weighting | None |
| SmoothL1Loss | Robust regression loss | Built-in weighting | None |
| MacroAveragedFScore | F-score treating all classes equally | N/A | beta, initial_category_index |
| WeightedFScore | F-score weighted by class frequency | N/A | beta, initial_category_index |

Sources: [trax/layers/metrics.py](), [trax/layers/__init__.py:109-115]()

## Implementation Notes

### Weighting Mechanism

Trax implements a sophisticated weighting mechanism that works correctly in both single-device and multi-device settings. The `_n_weights_per_core` function ensures that weights are properly normalized across multiple devices during distributed training.

### Label Smoothing

Cross-entropy losses support label smoothing, which can help prevent overconfident predictions and improve generalization:

```
target_distributions *= (1. - label_smoothing)
target_distributions += label_smoothing / n_categories
```

This converts hard targets (one-hot vectors) into soft targets by allocating a small probability to non-target categories.

Sources: [trax/layers/metrics.py:637-653]()

## Usage Examples

To use a metric or loss layer:

1. Import the layer from `trax.layers`
2. Create an instance of the layer
3. Call the layer with appropriate inputs

For example, to compute category accuracy:

```python
accuracy_layer = tl.CategoryAccuracy()
accuracy = accuracy_layer([model_outputs, targets])
```

For training purposes, these layers are typically passed to a `TrainTask` or `EvalTask` in the training loop configuration. For more details on training configuration, see [Training System](#2.2).

Sources: [trax/layers/metrics_test.py:25-39]()

---

