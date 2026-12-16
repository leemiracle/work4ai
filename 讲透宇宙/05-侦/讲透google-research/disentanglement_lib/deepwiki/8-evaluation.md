<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/disentanglement_lib · page 8 Evaluation · fetched 2026-11-24 -->

# Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bin/dlib_evaluate](bin/dlib_evaluate)
- [disentanglement_lib/evaluation/evaluate.py](disentanglement_lib/evaluation/evaluate.py)
- [disentanglement_lib/visualize/visualize_irs.py](disentanglement_lib/visualize/visualize_irs.py)

</details>



This page documents the evaluation system in `disentanglement_lib`, which provides standardized protocols and metrics for assessing the quality of learned disentangled representations. The evaluation system enables researchers to quantitatively compare different disentanglement methods using a consistent set of metrics.

For information about training models to be evaluated, see [Training](#7). For visualization of evaluation results, see [Visualization](#9).

## Overview of the Evaluation System

The evaluation system in `disentanglement_lib` is designed to:

1. Load a trained representation model
2. Apply various disentanglement metrics to measure its quality
3. Save evaluation results for comparison and analysis

The system supports multiple evaluation metrics that assess different aspects of disentanglement, including:

- Factor VAE score
- Disentanglement, Completeness, and Informativeness (DCI)
- Mutual Information Gap (MIG)
- Separated Attribute Predictability (SAP) score
- Interventional Robustness Score (IRS)
- And several others

```mermaid
flowchart TD
    subgraph "Evaluation System"
        eval["evaluate.py"]
        
        subgraph "Metrics"
            factorVAE["factor_vae.py"]
            dci["dci.py"]
            mig["mig.py"]
            sap["sap_score.py"]
            irs["irs.py"]
            betaVAE["beta_vae.py"]
            downstream["downstream_task.py"]
            unsupervised["unsupervised_metrics.py"]
        end
        
        eval -->|"uses"| Metrics
    end
    
    model["Trained Model (TFHub Module)"] -->|"input"| eval
    dataset["Ground Truth Data"] -->|"input"| eval
    eval -->|"output"| results["Evaluation Results"]
```

Sources: [disentanglement_lib/evaluation/evaluate.py:16-162]()

## Evaluation Process

The evaluation process begins with a trained model that has been saved as a TFHub module. The system loads this model, extracts the representation function, and applies various metrics to assess the quality of the disentangled representation.

```mermaid
sequenceDiagram
    participant CLI as "Command-Line Interface"
    participant Eval as "evaluate.py"
    participant Model as "TFHub Module"
    participant Dataset as "Ground Truth Data"
    participant Metrics as "Evaluation Metrics"
    participant Results as "Results Directory"
    
    CLI->>Eval: Call with model_dir, output_dir
    Eval->>Eval: Parse gin configuration
    Eval->>Dataset: Load ground truth data
    Eval->>Model: Load representation function
    Eval->>Metrics: Call evaluation_fn with dataset and representation
    Metrics->>Eval: Return metrics results
    Eval->>Results: Save results to output directory
    Eval-->>CLI: Return
```

Sources: [disentanglement_lib/evaluation/evaluate.py:76-151](), [bin/dlib_evaluate:17-63]()

### Core Evaluation Function

The core evaluation function loads a representation from a TFHub module and computes metrics using a specified evaluation function:

```python
@gin.configurable(
    "evaluation", blacklist=["model_dir", "output_dir", "overwrite"])
def evaluate(model_dir,
             output_dir,
             overwrite=False,
             evaluation_fn=gin.REQUIRED,
             random_seed=gin.REQUIRED,
             name=""):
```

The function requires:
- `model_dir`: Directory containing the trained model
- `output_dir`: Directory to save evaluation results
- `evaluation_fn`: Function that computes metrics (specified via gin config)
- `random_seed`: Seed for reproducibility

Sources: [disentanglement_lib/evaluation/evaluate.py:75-151]()

## Evaluation Metrics

`disentanglement_lib` provides a comprehensive set of evaluation metrics for assessing different aspects of disentangled representations:

| Metric | Description | File |
|--------|-------------|------|
| Factor VAE Score | Measures disentanglement based on a classifier trained to identify the fixed factor | `factor_vae.py` |
| DCI | Evaluates Disentanglement, Completeness, and Informativeness | `dci.py` |
| MIG | Mutual Information Gap, measures information content | `mig.py` |
| SAP Score | Separated Attribute Predictability, measures predictability of factors | `sap_score.py` |
| IRS | Interventional Robustness Score, measures causal effects | `irs.py` |
| Beta VAE | Based on the Beta-VAE framework | `beta_vae.py` |
| Downstream Task | Evaluates usefulness for downstream tasks | `downstream_task.py` |
| Unsupervised Metrics | Metrics that don't require ground truth data | `unsupervised_metrics.py` |

```mermaid
graph TD
    subgraph "Evaluation Metrics"
        Supervised --> factorVAE["Factor VAE Score"]
        Supervised --> dci["DCI"]
        Supervised --> mig["MIG"]
        Supervised --> sap["SAP Score"]
        Supervised --> irs["IRS"]
        Supervised --> betaVAE["Beta VAE Score"]
        
        Downstream --> dt["Downstream Task"]
        Downstream --> rdt["Reduced Downstream Task"]
        Downstream --> sdt["Strong Downstream Task"]
        
        Unsupervised --> um["Unsupervised Metrics"]
    end
    
    RepFunction["Representation Function"] -->|"input to"| Supervised
    RepFunction -->|"input to"| Downstream
    RepFunction -->|"input to"| Unsupervised
    
    GT["Ground Truth Data"] -->|"input to"| Supervised
    GT -->|"input to"| Downstream
```

Sources: [disentanglement_lib/evaluation/evaluate.py:27-38]()

## Command-Line Interface

The `dlib_evaluate` tool provides a command-line interface for evaluating trained models:

```
dlib_evaluate --input_dir=PATH_TO_MODEL --output_dir=PATH_TO_SAVE_RESULTS \
    --gin_config=PATH_TO_GIN_CONFIG [--gin_bindings=...]
```

The tool supports two modes of operation:

1. **Single Evaluation**: Applies a single metric using specified gin config and bindings
2. **Multiple Evaluations**: Uses the `--gin_evaluation_config_glob` flag to apply multiple metrics defined in separate gin config files

Sources: [bin/dlib_evaluate:17-63]()

## Using the Evaluation System

### Basic Usage

To evaluate a model with a specific metric:

1. Prepare a gin configuration file that specifies the evaluation metric to use
2. Run the evaluation command:

```bash
dlib_evaluate --input_dir=/path/to/model --output_dir=/path/to/results \
    --gin_config=evaluation_config.gin
```

### Multiple Metrics

To evaluate a model with multiple metrics:

1. Create separate gin config files for each metric
2. Run the evaluation command with the glob pattern:

```bash
dlib_evaluate --input_dir=/path/to/model --output_dir=/path/to/results \
    --gin_evaluation_config_glob="configs/metrics/*.gin"
```

This will create subdirectories for each metric in the output directory.

Sources: [bin/dlib_evaluate:42-59]()

## Metric Visualization

Some metrics, such as the Interventional Robustness Score (IRS), provide visualization tools to help interpret the results. For example, the IRS visualization shows the interventional effects between latent variables and ground truth factors.

```mermaid
graph TD
    subgraph "IRS Visualization"
        visIRS["visualize_irs.py"]
        visIRS -->|"generates"| intervEffect["Interventional Effect Matrix"]
        visIRS -->|"calculates"| scoreMatrix["Disentanglement Score Matrix"]
    end
    
    genFactors["Ground Truth Factors"] -->|"input"| visIRS
    latents["Latent Representations"] -->|"input"| visIRS
    visIRS -->|"outputs"| plots["Visualization Plots"]
```

The visualization helps researchers understand how changes in ground truth factors affect the latent representation, which is a key aspect of disentanglement.

Sources: [disentanglement_lib/visualize/visualize_irs.py:16-147]()

## Implementation Details

### Representation Function

The evaluation system extracts the representation function from the trained model using TensorFlow Hub:

```python
with hub.eval_function_for_module(module_path) as f:
    def _representation_function(x):
        """Computes representation vector for input images."""
        output = f(dict(images=x), signature="representation", as_dict=True)
        return np.array(output["default"])
```

This function is then passed to the evaluation metrics to compute the disentanglement scores.

Sources: [disentanglement_lib/evaluation/evaluate.py:120-125]()

### Results Management

The evaluation results are saved to the output directory, along with the elapsed time:

```python
results_dict["elapsed_time"] = time.time() - experiment_timer
results.update_result_directory(results_dir, "evaluation", results_dict,
                              original_results_dir)
```

This enables consistent tracking and comparison of results across different models and metrics.

Sources: [disentanglement_lib/evaluation/evaluate.py:146-151]()

## Integration with Other Components

The evaluation system integrates with other components of the `disentanglement_lib`:

```mermaid
flowchart TD
    subgraph "DisentanglementLib"
        Training -->|"produces"| Model
        Model -->|"input to"| Evaluation
        Evaluation -->|"produces"| Results
        Results -->|"input to"| Visualization
        Results -->|"input to"| Analysis
    end
    
    subgraph "Evaluation System Components"
        eval["evaluate.py"]
        metrics["Metrics Modules"]
        cli["dlib_evaluate"]
        
        cli -->|"calls"| eval
        eval -->|"uses"| metrics
    end
```

The evaluation system is designed to work with models trained using the library's training infrastructure and produces results that can be visualized and analyzed using other components.

Sources: [disentanglement_lib/evaluation/evaluate.py:16-162](), [bin/dlib_evaluate:17-63]()

---

