<!-- source: DeepWiki mcp.deepwiki.com · repo Speech-Arena/speech_df_arena · page 5 Glossary · fetched 2026-12-09 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Models/model_factory.py](Models/model_factory.py)
- [README.md](README.md)
- [utils/augmentation_utils/noise_augmentation.py](utils/augmentation_utils/noise_augmentation.py)
- [utils/augmentation_utils/voip_augmentation.py](utils/augmentation_utils/voip_augmentation.py)
- [utils/evaluation_helper.py](utils/evaluation_helper.py)
- [utils/metrics.py](utils/metrics.py)

</details>



This page provides definitions for codebase-specific terms, acronyms, and domain concepts used throughout the Speech DF Arena toolkit. It serves as a reference for onboarding engineers to understand the relationship between mathematical concepts (like EER) and their implementation in the code.

## Core Concepts & Metrics

### EER (Equal Error Rate)
The primary metric used to evaluate deepfake detection performance. It is the point where the False Acceptance Rate (FAR) and False Rejection Rate (FRR) are equal.
*   **Implementation**: Calculated in `utils/metrics.py` by finding the minimum absolute difference between FRR and FAR arrays [utils/metrics.py:68-71]().
*   **Data Flow**: `compute_metrics` reads a score file and a protocol file, merges them, and passes the resulting arrays to `compute_eer` [utils/metrics.py:126-132]().

### Pooled EER
An aggregate metric calculated by combining scores from multiple datasets for a single model before computing the EER.
*   **Implementation**: `compute_pooled_eer` in `utils/metrics.py` [utils/metrics.py:139-178]().
*   **Process**: It aligns scores and metadata for all protocols evaluated in a run, concatenates them into a single `pooled_df`, and then calls `compute_metrics` on this aggregate [utils/metrics.py:159-175]().

### DET Curve (Detection Error Tradeoff)
A plot of error rates for binary classification systems, showing how FAR and FRR vary with the decision threshold.
*   **Implementation**: `compute_det_curve` in `utils/metrics.py` [utils/metrics.py:5-48]().
*   **Logic**: It sorts all scores, computes cumulative sums of labels to determine trial sums, and returns arrays of FRR, FAR, and corresponding thresholds [utils/metrics.py:28-48]().

### Score File
A text file generated during model evaluation containing the model's prediction for each audio file.
*   **Format**: Space-separated values: `file_name cm_score` [utils/metrics.py:115-120]().
*   **Generation**: Models write these files during the PyTorch Lightning `test_step`. The path is managed by `evaluate_across_models_across_datasets` [utils/evaluation_helper.py:52-53]().

### Protocol File
A CSV file defining the ground truth for a dataset.
*   **Format**: `file_name,label` where label is either `bonafide` or `spoof` [README.md:34-41]().
*   **Usage**: Used by `DataModule` to load audio [utils/evaluation_helper.py:69-71]() and by `compute_metrics` to validate predictions [utils/metrics.py:108-113]().

---

## Code Entity Mapping: Metrics and Evaluation

The following diagram maps the conceptual "Natural Language" requirements of evaluation to the specific functions and files in the codebase.

**Evaluation Data Flow Diagram**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Calculate Model Accuracy"]
        B["Aggregate Multiple Datasets"]
        C["Determine Decision Threshold"]
    end

    subgraph "Code Entity Space"
        A --> D["compute_metrics() in utils/metrics.py"]
        D --> E["compute_f1_accuracy()"]
        B --> F["compute_pooled_eer() in utils/metrics.py"]
        C --> G["compute_eer() in utils/metrics.py"]
        G --> H["compute_det_curve()"]
    end

    subgraph "Data Entities"
        I["protocol.csv"] -- "Merged by pandas" --> D
        J["scores.txt"] -- "Merged by pandas" --> D
    end
```
**Sources:** [utils/metrics.py:5-178](), [utils/evaluation_helper.py:78-81]()

---

## System Components

### ModelFactory
A structural pattern used to dynamically instantiate models based on their name.
*   **Implementation**: `Models/model_factory.py` [Models/model_factory.py:3-15]().
*   **Mechanism**: Uses `importlib.import_module` to load the specific model script from the `Models/` directory and calls its `load_model` function [Models/model_factory.py:7-9]().

### DataModule
A PyTorch Lightning abstraction that encapsulates all data loading logic.
*   **Implementation**: `utils/datamodule.py` (referenced in `evaluation_helper.py` [utils/evaluation_helper.py:5]()).
*   **Responsibility**: Handles audio loading, fixed-length trimming (4 seconds), and batching [README.md:93](), [utils/evaluation_helper.py:69]().

---

## Augmentation Terms

### RIR (Room Impulse Response)
Used in noise augmentation to simulate reverberation.
*   **Implementation**: `NoiseDataAugmentation.add_reverb` [utils/augmentation_utils/noise_augmentation.py:63-68]().
*   **Logic**: Convolves the audio waveform with a randomly selected RIR file using `scipy.signal.convolve` [utils/augmentation_utils/noise_augmentation.py:67]().

### VoIP (Voice over IP)
Simulates the degradations introduced by digital telephony.
*   **Components**:
    *   **Packet Loss**: Zeroes out random frames of audio [utils/augmentation_utils/voip_augmentation.py:13-34]().
    *   **Jitter**: Applies random shifts using `torch.roll` [utils/augmentation_utils/voip_augmentation.py:40-45]().
    *   **Codecs**: Simulates G.711, G.722, and Opus using `ffmpeg` [utils/augmentation_utils/voip_augmentation.py:50-81]().

---

## Code Entity Mapping: Model Orchestration

This diagram illustrates how the CLI arguments translate into model objects and evaluation loops.

**Orchestration Logic Diagram**
```mermaid
graph LR
    subgraph "CLI Space"
        CLI["evaluate.py --models --protocol_files"]
    end

    subgraph "Orchestrator (utils/evaluation_helper.py)"
        EVAL["evaluate_across_models_across_datasets()"]
        M_LOOP["for model in models"]
        P_LOOP["for protocol in protocols"]
    end

    subgraph "Factory & Model Space"
        MF["ModelFactory.get_model()"]
        MOD["Specific Model (e.g., AASIST)"]
        PL["pl.Trainer.test()"]
    end

    CLI --> EVAL
    EVAL --> M_LOOP
    M_LOOP --> MF
    MF --> MOD
    M_LOOP --> P_LOOP
    P_LOOP --> PL
    PL -- "Uses" --> MOD
```
**Sources:** [utils/evaluation_helper.py:19-83](), [Models/model_factory.py:5-15]()

---

## Supported Datasets Reference

| Dataset Name | Code Identifier | Description |
| :--- | :--- | :--- |
| ASVSpoof 2019 | `asvspoof_2019` | Logical Access (LA) and Physical Access (PA) tasks [README.md:13](). |
| ASVSpoof 2021 | `asvspoof_2021_la/df` | Logical Access and Deepfake tasks [README.md:14-15](). |
| ASVSpoof 2024 | `asvspoof_2024` | Latest iteration of the ASVSpoof challenge [README.md:16](). |
| ADD 2022/2023 | `add_2022/2023_...` | Audio Deepfake Detection challenge datasets [README.md:19-22](). |
| In the Wild | `in_the_wild` | Real-world deepfake samples [README.md:26](). |
| Codecfake | `codecfake` | Dataset focused on codec-compressed deepfakes [README.md:18](). |

**Sources:** [README.md:11-26](), [README.md:103]()