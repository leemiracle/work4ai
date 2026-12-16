<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/hardware-aware-transformers · page 6 Dataset Configurations and Evaluation · fetched 2026-11-22 -->

# Dataset Configurations and Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [configs/iwslt14.de-en/test.sh](configs/iwslt14.de-en/test.sh)
- [configs/wmt14.en-de/test.sh](configs/wmt14.en-de/test.sh)
- [configs/wmt14.en-fr/test.sh](configs/wmt14.en-fr/test.sh)
- [configs/wmt19.en-de/test.sh](configs/wmt19.en-de/test.sh)

</details>



This section provides an overview of the four primary translation benchmarks supported by the Hardware-Aware Transformer (HAT) framework. It covers the data preparation pipelines, evaluation methodologies, and the organizational structure of task-specific configurations.

The HAT framework is designed to be extensible across different scales of translation tasks, ranging from the small-scale IWSLT'14 De-En to the large-scale WMT'14 En-Fr dataset [README.md:43-48](). Each task includes dedicated shell scripts for preprocessing, binarization, and standardized evaluation using BLEU and SacreBLEU metrics.

## Supported Benchmarks

The repository organizes datasets into four main categories based on their scale and linguistic pairs:

| Task | Task Name | Train Set | Validation Set | Test Set |
| :--- | :--- | :--- | :--- | :--- |
| **WMT'14 En-De** | `wmt14.en-de` | WMT'16 | newstest2013 | newstest2014 |
| **WMT'14 En-Fr** | `wmt14.en-fr` | WMT'14 | newstest2012/13 | newstest2014 |
| **WMT'19 En-De** | `wmt19.en-de` | WMT'19 | newstest2017 | newstest2018 |
| **IWSLT'14 De-En** | `iwslt14.de-en` | IWSLT'14 | IWSLT'14 valid | TED tst2010-12 |

Sources: [README.md:43-48]()

## Data Preparation Pipeline

The preparation of datasets follows a two-step process: tokenization/BPE encoding and binarization for efficient loading during training.

1.  **Preprocessing**: Each task directory contains a `preprocess.sh` script that handles downloading raw data, applying Byte Pair Encoding (BPE), and cleaning the corpus [README.md:50-53]().
2.  **Preprocessed Binaries**: For users who wish to skip the time-consuming preprocessing stage, the framework provides `get_preprocessed.sh` scripts to download ready-to-use binary files directly into the `data/binary/` directory [README.md:55-58]().

### Data-to-Code Mapping
The following diagram illustrates how the shell scripts in the `configs/` directory interact with the core execution scripts to prepare and evaluate data.

**Data Pipeline Workflow**
```mermaid
graph TD
    subgraph "Data Preparation"
        A["preprocess.sh"] -- "invokes" --> B["fairseq-preprocess"]
        C["get_preprocessed.sh"] -- "downloads" --> D["data/binary/"]
    end

    subgraph "Evaluation Execution"
        E["test.sh"] -- "calls" --> F["generate.py"]
        F -- "outputs" --> G["gen.out"]
        G -- "piped to" --> H["score.py"]
    end

    D --> F
```
Sources: [README.md:50-58](), [configs/wmt14.en-de/test.sh:12-21](), [configs/iwslt14.de-en/test.sh:12-21]()

## Evaluation and Scoring

Evaluation is standardized across all tasks via `test.sh` scripts located in the respective `configs/[task_name]/` directories. These scripts automate the process of model inference and metric calculation.

*   **Inference**: The scripts utilize `generate.py` with task-specific hyperparameters (e.g., beam size of 4 for WMT tasks, 5 for IWSLT) [configs/wmt14.en-de/test.sh:16](), [configs/iwslt14.de-en/test.sh:16]().
*   **Metrics**: Two types of BLEU scores are supported:
    *   **Normal BLEU**: Calculated using internal fairseq-style tokenization [configs/wmt14.en-de/test.sh:31-34]().
    *   **SacreBLEU**: Calculated by detokenizing the output using `sacremoses` and running `score.py --sacrebleu` to ensure reproducibility and comparability with other research [configs/wmt14.en-de/test.sh:35-42]().

**Evaluation Script Logic**
```mermaid
graph TD
    Start["test.sh [checkpoint] [config]"] --> Gen["python generate.py"]
    Gen --> Output["gen.out"]
    Output --> Choice{Metric Type?}
    Choice -- "normal" --> Norm["grep ^H | score.py"]
    Choice -- "sacre" --> Sacre["sacremoses detokenize | score.py --sacrebleu"]
    Norm --> Result["Final BLEU"]
    Sacre --> Result
```
Sources: [configs/wmt14.en-de/test.sh:28-43](), [configs/iwslt14.de-en/test.sh:28-42]()

## Child Pages

For detailed instructions on specific dataset families, including their unique preprocessing requirements, pre-searched SubTransformer configurations for various hardware (Raspberry Pi, Xeon, TITAN Xp), and specific evaluation parameters, refer to the child pages below:

*   **[WMT Datasets (En-De and En-Fr)](#6.1)**: Detailed guide for WMT'14 benchmarks, including hardware-specific configurations for edge and server CPUs.
*   **[WMT'19 En-De and IWSLT'14 De-En Datasets](#6.2)**: Coverage of the high-resource WMT'19 task and the low-resource IWSLT task, focusing on GPU-optimized search results.

Sources: [README.md:66-70](), [configs/wmt19.en-de/test.sh:1-45](), [configs/iwslt14.de-en/test.sh:1-45]()

---

