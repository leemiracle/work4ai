<!-- source: DeepWiki mcp.deepwiki.com · repo k2-fsa/OmniVoice · page 5 Training · fetched 2026-11-19 -->

# Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/training.md](docs/training.md)
- [omnivoice/training/builder.py](omnivoice/training/builder.py)

</details>



The OmniVoice training system is designed for high-performance, large-scale training of diffusion language models. It leverages `HuggingFace Accelerate` and `DeepSpeed` to handle multi-GPU distribution, mixed-precision training, and efficient gradient accumulation. The system supports training from scratch on massive datasets like Emilia, as well as fine-tuning from pretrained checkpoints.

### Training Overview

Training is driven by the `omnivoice.cli.train` entrypoint [docs/training.md:31-31](), which initializes the `OmniTrainer` to manage the optimization loop. The process is governed by two primary configuration files: a **Training Config** (hyperparameters, paths, logging) and a **Data Config** (dataset manifests and sampling ratios) [docs/training.md:5-5]().

The training setup is orchestrated by `omnivoice.training.builder.build_model_and_tokenizer`, which handles the expansion of the LLM vocabulary to include special tokens like `<|lang_start|>` and `<|instruct_start|>` [omnivoice/training/builder.py:49-79]().

#### Core Components
*   **Launcher**: Uses `accelerate launch` to manage distributed processes across multiple GPUs [docs/training.md:28-35]().
*   **Optimizer**: Supports standard LLM optimization techniques, typically using AdamW with a peak learning rate around `1e-4` for scratch training [docs/training.md:20-20]().
*   **Data Loading**: Utilizes a sophisticated pipeline involving `WebDataset` and `PackingIterableDataset` for streaming and packing large-scale tokenized audio data into fixed-size token batches [omnivoice/training/builder.py:125-150]().

### Training Execution and Component Mapping

The following diagrams illustrate how the training command maps to the underlying code entities and how the system builds the model from a base LLM.

**Training Execution Flow**
```mermaid
graph TD
    subgraph "CLI Layer"
        START["accelerate launch"] --> TRAIN_CLI["omnivoice.cli.train"]
    end

    subgraph "Configuration Space"
        TRAIN_CLI --> T_CONFIG["TrainingConfig"]
        TRAIN_CLI --> D_CONFIG["DataConfig"]
    end

    subgraph "Builder Logic"
        TRAIN_CLI --> BUILDER["omnivoice.training.builder"]
        BUILDER --> B_MOD["build_model_and_tokenizer()"]
        BUILDER --> B_DATA["build_dataloaders()"]
    end

    subgraph "Logic Layer"
        TRAIN_CLI --> OT["OmniTrainer Class"]
        OT --> ACCEL["Accelerator (HF)"]
        OT --> OPT["Optimizer & Scheduler"]
        OT --> LOOP["Training Loop"]
    end

    subgraph "Persistence"
        LOOP --> CKPT["save_checkpoint()"]
        LOOP --> LOG["TrainLogger / TensorBoard"]
    end
```
Sources: [docs/training.md:14-35](), [omnivoice/training/builder.py:18-27]()

**Model Construction Mapping**
```mermaid
graph LR
    subgraph "Base Components"
        LLM["AutoModel (Qwen)"]
        TOKEN["AutoTokenizer"]
    end

    subgraph "OmniVoice Assembly"
        B_MOD["build_model_and_tokenizer"]
        B_MOD --> ADD_T["tokenizer.add_special_tokens"]
        B_MOD --> RESIZE["model.llm.resize_token_embeddings"]
        B_MOD --> OV["OmniVoice(config, llm)"]
    end

    LLM --> B_MOD
    TOKEN --> B_MOD
```
Sources: [omnivoice/training/builder.py:49-122]()

---

### Launching and Resuming

#### Starting Training
To start a new training run, specify the number of GPUs and the configuration files. The `batch_tokens` parameter in the config defines the number of tokens processed per GPU per step [docs/training.md:21-21]().

```bash
accelerate launch \
    --gpu_ids "0,1,2,3,4,5,6,7" \
    --num_processes 8 \
    -m omnivoice.cli.train \
    --train_config examples/config/train_config_emilia.json \
    --data_config examples/config/data_config_emilia.json \
    --output_dir exp/omnivoice_emilia
```
Sources: [docs/training.md:27-35]()

#### Resuming vs. Fine-tuning
The system distinguishes between resuming an interrupted run and starting a new fine-tuning task from a pretrained model.

| Mode | Config Key | Behavior |
|---|---|---|
| **Resume** | `resume_from_checkpoint` | Restores model weights, optimizer state, and scheduler step [docs/training.md:39-45](). |
| **Fine-tune** | `init_from_checkpoint` | Loads model weights via `OmniVoice.from_pretrained`; resets optimizer and scheduler for a new task [omnivoice/training/builder.py:80-87](), [docs/training.md:49-55](). |

Sources: [docs/training.md:37-55](), [omnivoice/training/builder.py:80-87]()

---

### Monitoring and Logging

The training system uses a `TrainLogger` to track metrics. By default, logs are written to TensorBoard within the specified `output_dir` [docs/training.md:59-62]().

**Monitored Metrics:**
*   **Loss**: Total diffusion loss and per-task losses.
*   **Learning Rate**: Current LR after scheduler updates.
*   **Throughput**: Tokens per second across the cluster.

**Monitoring System Architecture**
```mermaid
graph LR
    subgraph "Execution"
        STEP["Training Step"]
    end

    subgraph "Logging System"
        STEP --> TL["TrainLogger"]
        TL --> TB["TensorBoard Event Files"]
        TL --> STDOUT["Console Output"]
    end

    subgraph "Visualization"
        TB --> VIEW["tensorboard --logdir"]
    end
```
Sources: [docs/training.md:57-62]()

---

### Detailed Documentation

For specific details on configuring, implementing, or running training, refer to the following child pages:

*   **[Training Configuration](#5.1)**: Complete reference for `TrainingConfig` fields, hyperparameters, and the JSON schema for data manifests.
*   **[Training Loop and Checkpointing](#5.2)**: Deep dive into the `OmniTrainer` internals, including DeepSpeed integration, gradient accumulation, and the checkpoint saving mechanism.
*   **[Training Examples and Scripts](#5.3)**: Practical guide for using `run_emilia.sh` and `run_finetune.sh` to automate the multi-stage pipeline (data check → tokenization → training).

---

