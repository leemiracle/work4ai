<!-- source: DeepWiki mcp.deepwiki.com · repo asteroid-team/asteroid · page 6 Evaluation and Metrics · fetched 2026-12-09 -->

# Evaluation and Metrics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [asteroid/binarize.py](asteroid/binarize.py)
- [asteroid/data/__init__.py](asteroid/data/__init__.py)
- [asteroid/data/vad_dataset.py](asteroid/data/vad_dataset.py)
- [asteroid/losses/soft_f1.py](asteroid/losses/soft_f1.py)
- [asteroid/metrics.py](asteroid/metrics.py)
- [egs/LibriVAD/README.md](egs/LibriVAD/README.md)
- [egs/LibriVAD/eval.py](egs/LibriVAD/eval.py)
- [egs/LibriVAD/local/conf.yml](egs/LibriVAD/local/conf.yml)
- [egs/LibriVAD/local/generate_librivad.sh](egs/LibriVAD/local/generate_librivad.sh)
- [egs/LibriVAD/local/prepare_data.sh](egs/LibriVAD/local/prepare_data.sh)
- [egs/kinect-wsj/DeepClustering/eval.py](egs/kinect-wsj/DeepClustering/eval.py)
- [egs/wham/ConvTasNet/eval.py](egs/wham/ConvTasNet/eval.py)
- [egs/wham/DPRNN/eval.py](egs/wham/DPRNN/eval.py)
- [egs/wham/DynamicMixing/eval.py](egs/wham/DynamicMixing/eval.py)
- [egs/wham/TwoStep/eval.py](egs/wham/TwoStep/eval.py)
- [egs/whamr/TasNet/eval.py](egs/whamr/TasNet/eval.py)
- [egs/wsj0-mix/DeepClustering/eval.py](egs/wsj0-mix/DeepClustering/eval.py)
- [tests/metrics_test.py](tests/metrics_test.py)

</details>



This page documents the evaluation framework and performance metrics used in Asteroid for assessing audio source separation and enhancement models. The evaluation system provides standardized methods to calculate various audio quality metrics and offers utilities for tracking, reporting, and visualizing model performance.

For information about loss functions used during training, see [Loss Functions](#6.1).

## Overview of Evaluation in Asteroid

Asteroid offers a comprehensive evaluation framework that enables researchers to:

1. Compute standard audio source separation metrics
2. Compare model performance with baseline methods
3. Track metrics across experiments
4. Generate evaluation reports and visualizations
5. Publish models with performance metadata

```mermaid
flowchart TD
    A["Audio Separation Model"] --> B["Model Output (Estimated Sources)"]
    C["Ground Truth Sources"] --> D["Metrics Calculation"]
    B --> D
    E["Mixture"] --> D
    
    D --> F["Single-example Metrics"]
    F --> G["Metrics Tracker"]
    G --> H["Summary Metrics"]
    H --> I["Reporting & Visualization"]
    H --> J["Model Publishing"]
    
    subgraph "Asteroid Metrics Framework"
        D
        G
    end
    
    subgraph "Input/Output"
        A
        B
        C
        E
    end
    
    subgraph "Reporting & Model Sharing"
        I
        J
    end
```

Sources: [asteroid/metrics.py:17-117](), [egs/wham/ConvTasNet/eval.py:42-126]()

## Supported Metrics

Asteroid supports various metrics for evaluating audio source separation and enhancement performance. These metrics can be broadly categorized as:

### Source Separation Metrics

These metrics quantify how well the model separates sources from mixtures:

| Metric | Description | Range | Higher is Better |
|--------|-------------|-------|------------------|
| SI-SDR | Scale-Invariant Signal-to-Distortion Ratio | -∞ to ∞ | Yes |
| SDR | Signal-to-Distortion Ratio | -∞ to ∞ | Yes |
| SIR | Signal-to-Interference Ratio | -∞ to ∞ | Yes |
| SAR | Signal-to-Artifacts Ratio | -∞ to ∞ | Yes |

### Speech Quality Metrics

These metrics are specifically designed to evaluate speech quality:

| Metric | Description | Range | Higher is Better |
|--------|-------------|-------|------------------|
| STOI | Short-Time Objective Intelligibility | 0 to 1 | Yes |
| PESQ | Perceptual Evaluation of Speech Quality | -0.5 to 4.5 | Yes |

### Classification Metrics

For tasks like Voice Activity Detection (VAD):

| Metric | Description | Range | Higher is Better |
|--------|-------------|-------|------------------|
| F1 Score | Harmonic mean of precision and recall | 0 to 1 | Yes |
| Accuracy | Ratio of correct predictions | 0 to 1 | Yes |
| Precision | Ratio of true positives to predicted positives | 0 to 1 | Yes |
| Recall | Ratio of true positives to actual positives | 0 to 1 | Yes |

### Speech Recognition Metrics

For evaluating the impact on speech recognition:

| Metric | Description | Range | Lower is Better |
|--------|-------------|-------|------------------|
| WER | Word Error Rate | 0 to ∞ | No |

Sources: [asteroid/metrics.py:14](), [egs/LibriVAD/eval.py:39](), [egs/wham/ConvTasNet/eval.py:39]()

## Core Metrics API

### `get_metrics` Function

The central function for computing metrics in Asteroid is `get_metrics()`:

```python
def get_metrics(
    mix,
    clean,
    estimate,
    sample_rate=16000,
    metrics_list="all",
    average=True,
    compute_permutation=False,
    ignore_metrics_errors=False,
    filename=None
):
```

This function takes mixture signals, clean reference signals, and estimated signals, then computes a range of metrics for both the input (mixture against clean) and output (estimate against clean).

Key parameters:
- `mix`: Mixture array
- `clean`: Reference array with clean sources
- `estimate`: Model's estimated source array
- `sample_rate`: Sampling rate of the audio clips
- `metrics_list`: Metrics to compute (default is all supported metrics)
- `average`: Whether to return averages (True) or per-sample metrics (False)
- `compute_permutation`: Whether to compute optimal permutation for multi-source evaluation
- `ignore_metrics_errors`: Whether to continue if some metrics fail to compute

The function returns a dictionary containing all requested metrics, with `input_` prefix for input metrics and no prefix for output metrics.

Sources: [asteroid/metrics.py:17-117]()

### Metric Tracking Classes

Asteroid provides specialized classes for tracking metrics during evaluation:

#### `MetricTracker`

```python
class MetricTracker:
    def __init__(
        self,
        sample_rate,
        metrics_list=tuple(ALL_METRICS),
        average=True,
        compute_permutation=False,
        ignore_metrics_errors=False,
    ):
```

This class tracks audio source separation metrics across multiple examples and provides methods to generate summary reports.

Key methods:
- `__call__`: Compute and store metrics for a single example
- `as_df`: Return metrics as a pandas DataFrame
- `final_report`: Generate summary metrics and optionally save to JSON

Sources: [asteroid/metrics.py:120-202]()

#### `F1Tracker`

```python
class F1Tracker(nn.Module):
    def __init__(self, epsilon=1e-7):
        # ...
    
    def forward(self, y_pred, y_true):
        # Computes accuracy, precision, recall, and F1 score
```

Specialized for binary classification tasks like Voice Activity Detection (VAD).

Sources: [asteroid/metrics.py:401-424]()

#### `WERTracker`

```python
class WERTracker:
    def __init__(self, model_name, trans_df, use_gpu=True):
        # ...
```

For tracking Word Error Rate in speech separation tasks, providing insight into how separation performance affects speech recognition.

Sources: [asteroid/metrics.py:216-398]()

## Evaluation Workflow

```mermaid
flowchart TD
    A["Load Model"] --> B["Load Test Dataset"]
    B --> C["Process Test Examples"]
    
    C --> D["For each example:"]
    D --> E["Forward pass through model"]
    E --> F["Compute metrics using get_metrics()"]
    F --> G["Store metrics"]
    F --> H["Save audio examples (optional)"]
    
    G --> I["Generate summary metrics"]
    I --> J["Save metrics to CSV/JSON"]
    I --> K["Visualization (optional)"]
    I --> L["Model publishing with metrics"]
    
    subgraph "Core Evaluation Process"
        C
        D
        E
        F
        G
    end
```

A typical evaluation script in Asteroid follows this pattern:

1. **Setup**: Load model and test dataset
2. **Process examples**: For each test example:
   - Forward pass through the model
   - Compute metrics using `get_metrics`
   - Save audio examples (optional)
3. **Generate reports**: Compute summary metrics and save to files
4. **Publish model**: Save model with performance metadata (optional)

Sources: [egs/wham/ConvTasNet/eval.py:42-126](), [egs/wham/DPRNN/eval.py:41-123](), [egs/whamr/TasNet/eval.py:44-117]()

### Computing Metrics for a Batch

The following pattern is commonly used in evaluation scripts to compute metrics for a single example:

```python
# Forward the network on the mixture
mix, sources = tensors_to_device(test_set[idx], device=model_device)
est_sources = model(mix[None, None])
loss, reordered_sources = loss_func(est_sources, sources[None], return_est=True)

# Convert to numpy for metrics calculation
mix_np = mix[None].cpu().data.numpy()
sources_np = sources.cpu().data.numpy()
est_sources_np = reordered_sources.squeeze(0).cpu().data.numpy()

# Compute metrics
utt_metrics = get_metrics(
    mix_np,
    sources_np,
    est_sources_np,
    sample_rate=conf["sample_rate"],
    metrics_list=compute_metrics,
)
```

This computes metrics comparing the estimated sources against the ground truth, with the mixture as a baseline.

Sources: [egs/wham/ConvTasNet/eval.py:66-81](), [egs/wham/DPRNN/eval.py:65-80]()

### Generating Summary Metrics

After computing metrics for all examples, summary statistics are generated:

```python
# Print and save summary metrics
final_results = {}
for metric_name in compute_metrics:
    input_metric_name = "input_" + metric_name
    ldf = all_metrics_df[metric_name] - all_metrics_df[input_metric_name]
    final_results[metric_name] = all_metrics_df[metric_name].mean()
    final_results[metric_name + "_imp"] = ldf.mean()
```

This computes both the absolute metric values and the improvements over the baseline (mixture).

Sources: [egs/wham/ConvTasNet/eval.py:108-113](), [egs/wham/DPRNN/eval.py:107-112]()

## Example Output Format

Evaluation results are typically saved in multiple formats:

### Per-Example Metrics

Individual example metrics are saved as JSON files:

```json
{
  "si_sdr": 12.45,
  "input_si_sdr": -5.27,
  "sdr": 12.83,
  "input_sdr": 0.14,
  "sir": 23.67,
  "input_sir": 0.14,
  "sar": 13.23,
  "input_sar": 65.57,
  "stoi": 0.96,
  "input_stoi": 0.71,
  "mix_path": "path/to/mixture.wav"
}
```

Sources: [egs/wham/ConvTasNet/eval.py:100-101]()

### Summary Metrics

Summary metrics are saved in a JSON file:

```json
{
  "si_sdr": 10.21,
  "si_sdr_imp": 15.48,
  "sdr": 10.44,
  "sdr_imp": 10.30,
  "sir": 20.11,
  "sir_imp": 19.97,
  "sar": 11.30,
  "sar_imp": -54.27,
  "stoi": 0.92,
  "stoi_imp": 0.21
}
```

The `_imp` suffix indicates the improvement over the input mixture.

Sources: [egs/wham/ConvTasNet/eval.py:116-117]()

### Full Metrics Table

All metrics for all examples are saved in a CSV file, allowing for detailed analysis:

```
,si_sdr,input_si_sdr,sdr,input_sdr,sir,input_sir,sar,input_sar,stoi,input_stoi,mix_path
0,12.45,-5.27,12.83,0.14,23.67,0.14,13.23,65.57,0.96,0.71,path/to/mix1.wav
1,8.97,-6.34,9.25,-0.24,19.54,-0.24,9.87,55.21,0.89,0.68,path/to/mix2.wav
...
```

Sources: [egs/wham/ConvTasNet/eval.py:104-105]()

## Integration with Model Publishing

Evaluation metrics are integrated with Asteroid's model publishing functionality, allowing models to be shared with their performance data:

```python
publishable = save_publishable(
    os.path.join(conf["exp_dir"], "publish_dir"),
    model_dict,
    metrics=final_results,
    train_conf=train_conf,
)
```

This enables seamless sharing of models along with their evaluation results on platforms like Hugging Face Hub.

Sources: [egs/wham/ConvTasNet/eval.py:121-126](), [egs/wham/DPRNN/eval.py:118-123]()

## Specialized Evaluation for Voice Activity Detection

For Voice Activity Detection (VAD) tasks, Asteroid provides specialized evaluation tools:

```mermaid
flowchart TD
    A["VAD Model"] --> B["Estimated Activity (0-1)"]
    B --> C["Binarize"]
    C --> D["Binary Sequence (0 or 1)"]
    E["Ground Truth"] --> F["F1Tracker"]
    D --> F
    F --> G["Metrics Calculation"]
    G --> H["accuracy / precision / recall / f1_score"]
    
    subgraph "VAD Evaluation Pipeline"
        B
        C
        D
        F
        G
    end
```

The `Binarize` class converts continuous predictions (0-1) to binary values (0 or 1) with stability constraints, and `F1Tracker` computes classification metrics.

Sources: [asteroid/binarize.py:5-175](), [egs/LibriVAD/eval.py:40-92](), [asteroid/metrics.py:401-424]()

## Usage Example

Here's a simple example of how to use the metrics functionality in Asteroid:

```python
import numpy as np
from asteroid.metrics import get_metrics

# Create example arrays
mix = np.random.randn(1, 16000)  # Single-channel mixture, 1 second at 16kHz
clean = np.random.randn(2, 16000)  # Two sources, 1 second each
est = np.random.randn(2, 16000)  # Estimated sources

# Compute metrics
metrics_dict = get_metrics(
    mix, 
    clean, 
    est, 
    sample_rate=16000, 
    metrics_list=["si_sdr", "sdr", "stoi"]
)

print(metrics_dict)
```

For more advanced use cases, `MetricTracker` can be used to track metrics across multiple examples:

```python
from asteroid.metrics import MetricTracker

# Initialize a tracker
tracker = MetricTracker(
    sample_rate=16000,
    metrics_list=["si_sdr", "sdr", "stoi"]
)

# Process multiple examples
for mix, clean, est in examples:
    tracker(mix=mix, clean=clean, estimate=est, filename="example.wav")

# Get final report
report = tracker.final_report(dump_path="final_metrics.json")
print(report)
```

Sources: [asteroid/metrics.py:55-76](), [asteroid/metrics.py:120-202]()

---

