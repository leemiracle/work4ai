<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/google-research · page 5 Program Synthesis · fetched 2026-11-24 -->

# Program Synthesis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aptamers_mlpd/preprocess/clustering.py](aptamers_mlpd/preprocess/clustering.py)
- [aptamers_mlpd/preprocess/utils.py](aptamers_mlpd/preprocess/utils.py)
- [aptamers_mlpd/simulation/pool.py](aptamers_mlpd/simulation/pool.py)
- [aptamers_mlpd/simulation/utils.py](aptamers_mlpd/simulation/utils.py)
- [bam/run.sh](bam/run.sh)
- [bitempered_loss/requirements.txt](bitempered_loss/requirements.txt)
- [bitempered_loss/run.sh](bitempered_loss/run.sh)
- [camp_zipnerf/internal/configs.py](camp_zipnerf/internal/configs.py)
- [cfq/README.md](cfq/README.md)
- [cfq/__init__.py](cfq/__init__.py)
- [cfq/cfq/__init__.py](cfq/cfq/__init__.py)
- [cfq/cfq/cfq.py](cfq/cfq/cfq.py)
- [cfq/docs/CONTRIBUTING.md](cfq/docs/CONTRIBUTING.md)
- [cfq/evaluate.py](cfq/evaluate.py)
- [cfq/evaluate_main.py](cfq/evaluate_main.py)
- [cfq/preprocess.py](cfq/preprocess.py)
- [cfq/preprocess_main.py](cfq/preprocess_main.py)
- [cfq/requirements.txt](cfq/requirements.txt)
- [cfq/run.sh](cfq/run.sh)
- [cfq/run_experiment.sh](cfq/run_experiment.sh)
- [cfq_pt_vs_sa/README.md](cfq_pt_vs_sa/README.md)
- [cfq_pt_vs_sa/cfq_scan_tasks.py](cfq_pt_vs_sa/cfq_scan_tasks.py)
- [cfq_pt_vs_sa/requirements.txt](cfq_pt_vs_sa/requirements.txt)
- [cfq_pt_vs_sa/rewrite_sparql.py](cfq_pt_vs_sa/rewrite_sparql.py)
- [cfq_pt_vs_sa/rewrite_sparql_test.py](cfq_pt_vs_sa/rewrite_sparql_test.py)
- [dql_grasping/requirements.txt](dql_grasping/requirements.txt)
- [ev3/examples/cifar10/train.py](ev3/examples/cifar10/train.py)
- [ev3/examples/cifar_kd/train.py](ev3/examples/cifar_kd/train.py)
- [fvlm/data/loader.py](fvlm/data/loader.py)
- [fvlm/utils/checkpoint_utils.py](fvlm/utils/checkpoint_utils.py)
- [gen_patch_neural_rendering/src/datasets/base.py](gen_patch_neural_rendering/src/datasets/base.py)
- [gen_patch_neural_rendering/src/utils/render_utils.py](gen_patch_neural_rendering/src/utils/render_utils.py)
- [graph_embedding/watch_your_step/README.md](graph_embedding/watch_your_step/README.md)
- [graph_embedding/watch_your_step/requirements.txt](graph_embedding/watch_your_step/requirements.txt)
- [ipagnn/lib/workflows.py](ipagnn/lib/workflows.py)
- [ipagnn/runners/analysis_runner.py](ipagnn/runners/analysis_runner.py)
- [ipagnn/runners/default.py](ipagnn/runners/default.py)
- [latent_programmer/decomposition_expanding_layer/input_pipeline.py](latent_programmer/decomposition_expanding_layer/input_pipeline.py)
- [latent_programmer/decomposition_expanding_layer/train.py](latent_programmer/decomposition_expanding_layer/train.py)
- [latent_programmer/decomposition_transformer_attention/decomposition_models.py](latent_programmer/decomposition_transformer_attention/decomposition_models.py)
- [latent_programmer/decomposition_transformer_attention/input_pipeline.py](latent_programmer/decomposition_transformer_attention/input_pipeline.py)
- [latent_programmer/decomposition_transformer_attention/train.py](latent_programmer/decomposition_transformer_attention/train.py)
- [latent_programmer/models/base_models.py](latent_programmer/models/base_models.py)
- [latent_programmer/models/latent_models.py](latent_programmer/models/latent_models.py)
- [latent_programmer/models/relative_attention.py](latent_programmer/models/relative_attention.py)
- [latent_programmer/run.sh](latent_programmer/run.sh)
- [latent_programmer/spec_decomposition/cached_llm_access.py](latent_programmer/spec_decomposition/cached_llm_access.py)
- [latent_programmer/spec_decomposition/cached_llm_access_test.py](latent_programmer/spec_decomposition/cached_llm_access_test.py)
- [latent_programmer/spec_decomposition/decomposition_models.py](latent_programmer/spec_decomposition/decomposition_models.py)
- [latent_programmer/spec_decomposition/end_to_end_predict.py](latent_programmer/spec_decomposition/end_to_end_predict.py)
- [latent_programmer/spec_decomposition/input_pipeline.py](latent_programmer/spec_decomposition/input_pipeline.py)
- [latent_programmer/spec_decomposition/llm_utils.py](latent_programmer/spec_decomposition/llm_utils.py)
- [latent_programmer/spec_decomposition/llm_utils_test.py](latent_programmer/spec_decomposition/llm_utils_test.py)
- [latent_programmer/spec_decomposition/train.py](latent_programmer/spec_decomposition/train.py)
- [latent_programmer/spec_decomposition/train_latent_programmer.py](latent_programmer/spec_decomposition/train_latent_programmer.py)
- [latent_programmer/tasks/deepcoder/dataset/write_data.py](latent_programmer/tasks/deepcoder/dataset/write_data.py)
- [latent_programmer/tasks/deepcoder/dataset/write_data_test.py](latent_programmer/tasks/deepcoder/dataset/write_data_test.py)
- [latent_programmer/tasks/deepcoder/deepcoder_dsl.py](latent_programmer/tasks/deepcoder/deepcoder_dsl.py)
- [latent_programmer/tasks/deepcoder/deepcoder_dsl_test.py](latent_programmer/tasks/deepcoder/deepcoder_dsl_test.py)
- [latent_programmer/tasks/deepcoder/experiment.py](latent_programmer/tasks/deepcoder/experiment.py)
- [latent_programmer/tasks/deepcoder/old_sample_random.py](latent_programmer/tasks/deepcoder/old_sample_random.py)
- [latent_programmer/tasks/deepcoder/old_sample_random_test.py](latent_programmer/tasks/deepcoder/old_sample_random_test.py)
- [latent_programmer/tasks/deepcoder/sample_random.py](latent_programmer/tasks/deepcoder/sample_random.py)
- [latent_programmer/tasks/robust_fill/dataset/experiment.py](latent_programmer/tasks/robust_fill/dataset/experiment.py)
- [latent_programmer/tasks/robust_fill/dataset/input_pipeline.py](latent_programmer/tasks/robust_fill/dataset/input_pipeline.py)
- [latent_programmer/tasks/robust_fill/dataset/test_dataset/program_tasks.tf_records-00000-of-00001](latent_programmer/tasks/robust_fill/dataset/test_dataset/program_tasks.tf_records-00000-of-00001)
- [latent_programmer/tasks/robust_fill/dataset/write_data.py](latent_programmer/tasks/robust_fill/dataset/write_data.py)
- [latent_programmer/tasks/robust_fill/dsl.py](latent_programmer/tasks/robust_fill/dsl.py)
- [latent_programmer/tasks/robust_fill/dsl_test.py](latent_programmer/tasks/robust_fill/dsl_test.py)
- [latent_programmer/tasks/robust_fill/sample_random.py](latent_programmer/tasks/robust_fill/sample_random.py)
- [latent_programmer/tasks/robust_fill/tokens.py](latent_programmer/tasks/robust_fill/tokens.py)
- [latent_programmer/tasks/scan/sample_random.py](latent_programmer/tasks/scan/sample_random.py)
- [latent_programmer/tasks/scan/sample_random_test.py](latent_programmer/tasks/scan/sample_random_test.py)
- [latent_programmer/tasks/scan/scan_vocab.py](latent_programmer/tasks/scan/scan_vocab.py)
- [latent_programmer/tasks/scan/translate_scan.py](latent_programmer/tasks/scan/translate_scan.py)
- [latent_programmer/tasks/scan/translate_scan_test.py](latent_programmer/tasks/scan/translate_scan_test.py)
- [latent_programmer/tasks/scan/write_data.py](latent_programmer/tasks/scan/write_data.py)
- [latent_programmer/train.py](latent_programmer/train.py)
- [latent_programmer/train_latent.py](latent_programmer/train_latent.py)
- [latent_programmer/train_lib.py](latent_programmer/train_lib.py)
- [latent_programmer/train_test.py](latent_programmer/train_test.py)

</details>



## Purpose and Scope

This document describes the **Latent Programmer** framework for neural program synthesis within the google-research repository. The system trains transformer-based models to automatically synthesize programs from input-output examples, supporting multiple domain-specific languages (DSLs) including RobustFill (string manipulation), DeepCoder (list manipulation), and SCAN (compositional commands).

The framework implements several approaches to program synthesis: specification decomposition, latent variable models with VQ-VAE, and specialized attention mechanisms. It also includes research on compositional generalization using benchmarks like the Compositional Freebase Questions (CFQ).

**Sources**: [latent_programmer/spec_decomposition/train.py:1-16](), [latent_programmer/train_latent.py:1-16](), [latent_programmer/decomposition_transformer_attention/train.py:1-16](), [cfq/README.md:1-11]()

## System Architecture Overview

The Latent Programmer framework consists of three major subsystems: model architectures, training pipelines, and domain-specific languages. These components work together to enable learning program synthesis from input-output examples.

Title: Program Synthesis Framework Architecture
```mermaid
graph TB
    subgraph "Domain-Specific Languages"
        ROBUSTFILL["RobustFill DSL<br/>latent_programmer/tasks/robust_fill/dsl.py"]
        DEEPCODER["DeepCoder DSL<br/>latent_programmer/tasks/deepcoder/deepcoder_dsl.py"]
        SCAN["SCAN<br/>latent_programmer/tasks/scan/"]
    end
    
    subgraph "Model Architectures"
        BASE["Base Transformer Models<br/>TransformerIOEncoder<br/>TransformerDecoder<br/>latent_programmer/models/base_models.py"]
        SPEC_DEC["Spec Decomposition Models<br/>DecomposeAttentionTransformer<br/>spec_decomposition/decomposition_models.py"]
        LATENT["Latent Models<br/>LatentProgramTransformer<br/>Autoencoder + VQ-VAE<br/>models/latent_models.py"]
        DECOMP_ATTN["Decomposition Attention<br/>Custom Attention Masks<br/>decomposition_transformer_attention/"]
    end
    
    subgraph "Training Infrastructure"
        TRAIN_SPEC["Spec Decomposition Training<br/>train.py<br/>4 model types"]
        TRAIN_LATENT["Latent Training<br/>train_latent.py<br/>VQ-VAE + Beam Search"]
        TRAIN_DECOMP["Decomposition Attention Training<br/>BOS special attention"]
        PREDICT["End-to-End Prediction<br/>end_to_end_predict.py<br/>Two-stage inference"]
    end
    
    subgraph "Data Generation"
        WRITE_DATA["write_data.py<br/>Synthetic Program Generation"]
        TFRECORDS["TFRecord Datasets<br/>decomposition_data<br/>entire_programs"]
        INPUT_PIPE["Input Pipeline<br/>input_pipeline.py<br/>Parse & Tokenize"]
    end
    
    ROBUSTFILL --> WRITE_DATA
    DEEPCODER --> WRITE_DATA
    WRITE_DATA --> TFRECORDS
    TFRECORDS --> INPUT_PIPE
    
    INPUT_PIPE --> TRAIN_SPEC
    INPUT_PIPE --> TRAIN_LATENT
    INPUT_PIPE --> TRAIN_DECOMP
    
    BASE --> SPEC_DEC
    BASE --> LATENT
    BASE --> DECOMP_ATTN
    
    SPEC_DEC --> TRAIN_SPEC
    LATENT --> TRAIN_LATENT
    DECOMP_ATTN --> TRAIN_DECOMP
    
    TRAIN_SPEC --> PREDICT
```

**Sources**: [latent_programmer/spec_decomposition/train.py:39-46](), [latent_programmer/train_latent.py:46-51](), [latent_programmer/models/base_models.py:1-32](), [latent_programmer/tasks/robust_fill/dataset/write_data.py:1-29]()

## Latent Programmer

The Latent Programmer approach focuses on using discrete latent variables to bridge the gap between high-level program intent and low-level code generation. This framework integrates VQ-VAE architectures with transformers to decompose the synthesis task.

For details, see [Latent Programmer](#5.1).

### Latent Model Architectures
The system utilizes `LatentProgramTransformer` which consists of three stages: an I/O encoder (`TransformerIOEncoder`), a latent predictor, and a program decoder. It uses discrete latent codes to represent compressed program structures.

### Training and VQ-VAE Integration
Training is split into pretraining (autoencoding programs) and joint training (predicting latents from I/O). The `commitment_cost_vq` parameter manages the VQ-VAE loss, ensuring the codebook effectively captures program semantics.

Title: Latent Programmer Model Flow
```mermaid
graph LR
    subgraph "Code Entity Space"
        IO_ENC["TransformerIOEncoder<br/>latent_programmer/models/base_models.py"]
        LAT_DEC["TransformerDecoder<br/>(Latent Predictor)"]
        VQ["VectorQuantizer<br/>(Discrete Codebook)"]
        PROG_DEC["TransformerDecoder<br/>(Program Generator)"]
    end

    subgraph "Natural Language Space"
        SPEC["Input/Output Examples<br/>(Specification)"]
    end

    SPEC --> IO_ENC
    IO_ENC --> LAT_DEC
    LAT_DEC --> VQ
    VQ --> PROG_DEC
    PROG_DEC --> RESULT["Synthesized Code"]
```

**Sources**: [latent_programmer/models/latent_models.py:31-167](), [latent_programmer/train_latent.py:99-105]()

## Compositional Generalization Benchmarks (CFQ)

The Compositional Freebase Questions (CFQ) benchmark is used to measure how well models generalize to unseen combinations of known components in semantic parsing.

For details, see [Compositional Generalization Benchmarks (CFQ)](#5.2).

### The CFQ Dataset
CFQ provides natural language questions paired with SPARQL queries. It is designed to evaluate "Maximum Compound Divergence" (MCD) splits, where the distribution of compounds (combinations of rules) in the test set differs significantly from the training set.

### Evaluation and Baseline Models
The repository includes scripts for preprocessing the dataset (`preprocess.py`) and evaluating various architectures, including LSTMs with attention and Transformers. Accuracy is measured on MCD splits (MCD1, MCD2, MCD3) to determine the degree of compositional generalization.

Title: CFQ Semantic Parsing Pipeline
```mermaid
graph TB
    subgraph "Natural Language Space"
        NL_Q["Natural Language Question<br/>(e.g. 'Who directed Inception?')"]
    end

    subgraph "Code Entity Space"
        PRE["preprocess.py<br/>tokenize_punctuation()"]
        SPARQL_PROC["preprocess_sparql()"]
        MODEL["T5 / Transformer / LSTM<br/>(Semantic Parser)"]
        SPARQL_Q["SPARQL Query<br/>(Freebase Schema)"]
    end

    NL_Q --> PRE
    PRE --> MODEL
    MODEL --> SPARQL_PROC
    SPARQL_PROC --> SPARQL_Q
```

**Sources**: [cfq/README.md:1-41](), [cfq/preprocess.py:31-60](), [cfq_pt_vs_sa/README.md:1-82]()

## Specification Decomposition

Specification decomposition involves breaking down a complex input-output task into smaller, intermediate sub-tasks. The framework uses `DecomposeAttentionTransformer` to handle these multi-stage synthesis workflows.

- **Aligned Relative Attention**: The `make_aligned_relative_position` function in `decomposition_models.py` aligns attention between target sequences and encoded I/O examples using separator tokens (`|`).
- **Two-Stage Prediction**: Inference often involves a `spec_decomposer_model` followed by a `synthesizer_model`. The `end_to_end_predict.py` script coordinates this by using execution results to guide the search for the next program part.

**Sources**: [latent_programmer/spec_decomposition/decomposition_models.py:39-76](), [latent_programmer/spec_decomposition/end_to_end_predict.py:130-162]()

## Domain-Specific Languages (DSLs)

The repository provides implementations for several DSLs used in program synthesis research:

| DSL | File Path | Description |
| :--- | :--- | :--- |
| **RobustFill** | `latent_programmer/tasks/robust_fill/dsl.py` | String manipulation (substring, concatenation, casing). |
| **DeepCoder** | `latent_programmer/tasks/deepcoder/deepcoder_dsl.py` | List manipulation (Map, Filter, ZipWith, Scanl1). |
| **SCAN** | `latent_programmer/tasks/scan/translate_scan.py` | Navigation commands (Compositional generalization test). |

**Sources**: [latent_programmer/tasks/robust_fill/dsl.py:1-20](), [latent_programmer/tasks/deepcoder/deepcoder_dsl.py:16-60](), [latent_programmer/tasks/scan/translate_scan.py:1-20]()

---

