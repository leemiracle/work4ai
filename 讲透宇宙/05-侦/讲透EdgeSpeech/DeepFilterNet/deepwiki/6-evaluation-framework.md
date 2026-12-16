<!-- source: DeepWiki mcp.deepwiki.com · repo Rikorose/DeepFilterNet · page 6 Evaluation Framework · fetched 2026-11-25 -->

# Evaluation Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DeepFilterNet/df/evaluation_utils.py](DeepFilterNet/df/evaluation_utils.py)
- [DeepFilterNet/df/io.py](DeepFilterNet/df/io.py)
- [DeepFilterNet/df/scripts/dnsmos_dns5.py](DeepFilterNet/df/scripts/dnsmos_dns5.py)
- [DeepFilterNet/df/scripts/print_model.py](DeepFilterNet/df/scripts/print_model.py)
- [DeepFilterNet/df/scripts/test_df.py](DeepFilterNet/df/scripts/test_df.py)
- [DeepFilterNet/df/scripts/test_dns_2020.py](DeepFilterNet/df/scripts/test_dns_2020.py)
- [DeepFilterNet/df/scripts/test_noisy_dnsmos.py](DeepFilterNet/df/scripts/test_noisy_dnsmos.py)
- [DeepFilterNet/df/scripts/test_voicebank_demand.py](DeepFilterNet/df/scripts/test_voicebank_demand.py)
- [libDF/src/logging.rs](libDF/src/logging.rs)

</details>



The DeepFilterNet Evaluation Framework provides a comprehensive system for assessing speech enhancement model performance using objective metrics. This framework enables automated testing against standard datasets, facilitates model comparisons with established benchmarks, and supports both single-file and batch evaluations.

## Overview

```mermaid
flowchart TB
    subgraph "Evaluation Process"
        Input["Audio Input\n(Clean/Noisy Pairs or Noisy Only)"]
        EvalLoop["Evaluation Loop"]
        Metrics["Speech Quality Metrics"]
        Output["Results\n(Console, CSV, etc.)"]
    end

    Input --> EvalLoop
    EvalLoop --> |"Process Each File"| Model
    Model --> |"Enhanced Audio"| Metrics
    Input --> |"Reference Audio"| Metrics
    Metrics --> Output
    
    subgraph "Model"
        LoadModel["Model Loading"]
        DFState["DF State"]
        Enhance["Enhancement Process"]
    end

    class EvalLoop,Metrics,Output,Model emphasis
```

Sources: [DeepFilterNet/df/evaluation_utils.py:90-149](), [DeepFilterNet/df/scripts/test_voicebank_demand.py:12-49]()

The evaluation framework allows for systematic comparison of speech enhancement models using standardized metrics like STOI, PESQ, SI-SDR, Composite metrics, and DNSMOS. It provides specialized evaluation loops for different scenarios, including reference-based evaluation and reference-free evaluation.

## Core Metrics System

```mermaid
classDiagram
    class Metric {
        <<abstract>>
        +name: Union[str, List[str]]
        +sr: int
        +enh_values: Dict
        +noisy_values: Dict
        +add(clean, enhanced, noisy, fn)
        +compute_metric(clean, degraded)*
        +mean(): Dict
        +flattend(): Dict
    }
    
    class MPMetric {
        +pool: Pool
        +worker_results: deque
        +is_joined: bool
        +add(clean, enhanced, noisy, fn)
        +join_pool()
    }
    
    class NoisyMetric {
        +add(enhanced, noisy, fn)
        +compute_metric(degraded)*
    }
    
    Metric <|-- MPMetric
    MPMetric <|-- NoisyMetric
    MPMetric <|-- StoiMetric
    MPMetric <|-- PesqMetric
    MPMetric <|-- CompositeMetric
    MPMetric <|-- SiSDRMetric
    NoisyMetric <|-- DnsMos5Metric
    NoisyMetric <|-- DnsMosP835LocalMetric
```

Sources: [DeepFilterNet/df/evaluation_utils.py:277-555]()

The metrics system is built on a class hierarchy that allows for consistent interface with multiprocessing capabilities. The base `Metric` class defines the common interface, while specific implementations handle different evaluation methodologies.

### Available Metrics

| Metric Type | Description | Implementation |
|-------------|-------------|----------------|
| STOI | Short-Time Objective Intelligibility | `StoiMetric` |
| PESQ | Perceptual Evaluation of Speech Quality | `PesqMetric` |
| SI-SDR | Scale-Invariant Signal-to-Distortion Ratio | `SiSDRMetric` |
| Composite | Combined metrics (PESQ, CSIG, CBAK, COVL, SSNR) | `CompositeMetric` |
| DNSMOS v1 | DNS Mean Opinion Score (original) | `DnsMosP835LocalMetric` |
| DNSMOS v5 | DNS Mean Opinion Score (latest version) | `DnsMos5Metric` |

Sources: [DeepFilterNet/df/evaluation_utils.py:78-87](), [DeepFilterNet/df/evaluation_utils.py:427-555]()

## Evaluation Loops

The framework provides three main evaluation loop functions:

### Reference-Based Evaluation

```python
evaluation_loop(
    df_state: DF,                  # DeepFilter state
    model,                         # PyTorch model
    clean_files: List[str],        # Clean reference files
    noisy_files: List[str],        # Noisy input files
    metrics: List[str],            # Metrics to compute
    save_audio_callback: Optional, # Callback to save enhanced audio
    n_workers: int,                # Multiprocessing workers
    csv_path_enh: Optional[str],   # Path to save enhanced metrics
    csv_path_noisy: Optional[str], # Path to save noisy metrics
    noisy_metric: bool             # Whether to compute metrics on noisy inputs
)
```

Sources: [DeepFilterNet/df/evaluation_utils.py:90-149]()

This function enhances noisy audio with the provided model and computes metrics between the enhanced audio and the clean reference.

### No-Reference Evaluation (DNSMOS)

```python
evaluation_loop_dns(
    df_state: DF,                  # DeepFilter state
    model,                         # PyTorch model
    noisy_files: List[str],        # Noisy input files
    metrics: List[str],            # Metrics to compute (v1 or v5)
    save_audio_callback: Optional, # Callback to save enhanced audio 
    n_workers: int,                # Multiprocessing workers
    eval_noisy: bool,              # Whether to evaluate noisy inputs
    csv_path_enh: Optional[str],   # Path to save enhanced metrics
    csv_path_noisy: Optional[str]  # Path to save noisy metrics
)
```

Sources: [DeepFilterNet/df/evaluation_utils.py:208-259]()

This function is specialized for DNSMOS evaluation, which doesn't require clean references.

### Pre-Enhanced Audio Evaluation

```python
evaluation_loop_dir_only(
    clean_files: List[str],        # Clean reference files
    enh_files: List[str],          # Enhanced audio files
    noisy_files: List[str],        # Noisy input files (optional)
    metrics: List[str],            # Metrics to compute
    n_workers: int,                # Multiprocessing workers
    csv_path_enh: Optional[str],   # Path to save enhanced metrics
    csv_path_noisy: Optional[str]  # Path to save noisy metrics
)
```

Sources: [DeepFilterNet/df/evaluation_utils.py:152-205]()

This function evaluates already enhanced audio files against clean references.

## DNSMOS Evaluation

DNSMOS (DNS Mean Opinion Score) is a specialized metric for evaluating speech quality without requiring clean references. It's particularly useful for real-world scenarios where clean references aren't available.

```mermaid
flowchart LR
    subgraph "DNSMOS Evaluation Pipeline"
        Audio["Audio Input"]
        Features["Extract Mel Features"]
        ONNXModels["ONNX Models\n(SIG/BAK/OVR & P808)"]
        Inference["Model Inference"]
        Scores["Quality Scores\n(SIG, BAK, OVRL, P808_MOS)"]
    end
    
    Audio --> Features
    Features --> Inference
    ONNXModels --> Inference
    Inference --> Scores
```

Sources: [DeepFilterNet/df/scripts/dnsmos_dns5.py:35-164]()

DeepFilterNet supports two versions of DNSMOS:
- **v1**: Original implementation (P.835)
- **v5**: Latest version with improved correlation to human ratings

The DNSMOS evaluator provides four main scores:
- **SIG**: Signal quality score (1-5)
- **BAK**: Background noise quality score (1-5)
- **OVRL**: Overall quality score (1-5)
- **P808_MOS**: P.808 Mean Opinion Score (1-5)

Sources: [DeepFilterNet/df/scripts/dnsmos_dns5.py:27-28](), [DeepFilterNet/df/scripts/dnsmos_dns5.py:160-163]()

## Evaluation Scripts

The framework includes several ready-to-use evaluation scripts for common datasets:

### VoiceBank-DEMAND Test Script

```mermaid
flowchart TB
    start["Script Entry Point"]
    init["Initialize Model & Parameters"]
    load["Load Dataset Files"]
    eval["Run Evaluation Loop"]
    result["Output Results"]
    
    start --> init
    init --> load
    load --> eval
    eval --> result
```

Sources: [DeepFilterNet/df/scripts/test_voicebank_demand.py:12-49]()

This script evaluates model performance on the VoiceBank-DEMAND dataset, which is a standard benchmark for speech enhancement.

### DNS Challenge Test Script

The DNS Challenge script evaluates performance on the DNS Challenge dataset (with optional reverb conditions).

Sources: [DeepFilterNet/df/scripts/test_dns_2020.py:12-60]()

### DNSMOS Evaluation Script

For reference-free evaluation, the DNSMOS script computes quality scores using the DNSMOS model.

Sources: [DeepFilterNet/df/scripts/test_noisy_dnsmos.py:12-66]()

## Integration with Model Testing

The evaluation framework is also used in the model testing pipeline to verify that models meet expected performance metrics:

```python
TARGET_METRICS = {
    "DeepFilterNet": {
        "composite": [2.31, 3.83, 2.36, 3.05, -2.76],
        "stoi": 0.9689,
        "sdr": 18.89,
    },
    "DeepFilterNet2": {
        "composite": [2.87, 4.17, 2.76, 3.51, -0.91],
        "stoi": 0.9726,
        "sdr": 19.42,
    },
    "DeepFilterNet3": {
        "composite": [3.05, 4.23, 2.77, 3.62, -1.52],
        "stoi": 0.9742,
        "sdr": 20.01,
    },
}
```

Sources: [DeepFilterNet/df/scripts/test_df.py:44-78]()

This allows for automated testing to ensure that model performance hasn't regressed during development.

## CSV Output Format

Evaluation results can be saved to CSV files for further analysis:

```
filename,SIG,BAK,OVRL,P808_MOS
file1.wav,4.23,3.87,4.01,3.92
file2.wav,3.98,4.12,3.95,3.85
...
```

Sources: [DeepFilterNet/df/evaluation_utils.py:262-274]()

The CSV files include per-file metrics that can be analyzed separately or aggregated for comprehensive evaluations.

## Usage Example

Here's a typical workflow for using the evaluation framework:

1. **Initialize the model and state**:
   ```python
   model, df_state, suffix = init_df(
       "DeepFilterNet3",  # or path to model
       post_filter=args.pf,
       log_level=args.log_level,
       config_allow_defaults=True
   )
   ```

2. **Prepare file lists**:
   ```python
   clean_files = glob.glob(clean_dir + "/*.wav")
   noisy_files = glob.glob(noisy_dir + "/*.wav")
   ```

3. **Run evaluation**:
   ```python
   metrics = evaluation_loop(
       df_state,
       model,
       clean_files,
       noisy_files,
       n_workers=4,
       metrics=["stoi", "composite", "sisdr"],
       csv_path_enh="results_enhanced.csv",
       csv_path_noisy="results_noisy.csv"
   )
   ```

4. **Access results**:
   ```python
   for k, v in metrics.items():
       print(f"{k}: {v}")
   ```

Sources: [DeepFilterNet/df/scripts/test_voicebank_demand.py:12-49]()

## Conclusion

The DeepFilterNet Evaluation Framework provides a comprehensive suite of tools for assessing speech enhancement performance. It supports multiple evaluation metrics, enables parallel processing for faster evaluation, and provides standardized workflows for common datasets. The framework is flexible enough to handle both reference-based evaluation (when clean speech is available) and reference-free evaluation (using DNSMOS).

For information about the training system, see [Training System](#5), and for deployment options, see [Deployment Options](#7).

---

