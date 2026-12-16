<!-- source: DeepWiki mcp.deepwiki.com · repo THUDM/GLM · page 7 Configuration and Command-line Interface · fetched 2026-11-19 -->

# Configuration and Command-line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [arguments.py](arguments.py)
- [blocklm_utils.py](blocklm_utils.py)
- [config_tasks/seq_cnndm.sh](config_tasks/seq_cnndm.sh)
- [config_tasks/seq_cnndm_org.sh](config_tasks/seq_cnndm_org.sh)
- [config_tasks/seq_customization.sh](config_tasks/seq_customization.sh)
- [config_tasks/seq_gigaword.sh](config_tasks/seq_gigaword.sh)
- [config_tasks/seq_squad_generation.sh](config_tasks/seq_squad_generation.sh)
- [config_tasks/seq_xsum.sh](config_tasks/seq_xsum.sh)
- [config_tasks/task_boolq.sh](config_tasks/task_boolq.sh)
- [config_tasks/task_cb.sh](config_tasks/task_cb.sh)
- [config_tasks/task_copa.sh](config_tasks/task_copa.sh)
- [config_tasks/task_multirc.sh](config_tasks/task_multirc.sh)
- [config_tasks/task_record.sh](config_tasks/task_record.sh)
- [config_tasks/task_rte.sh](config_tasks/task_rte.sh)
- [config_tasks/task_wic.sh](config_tasks/task_wic.sh)
- [config_tasks/task_wsc.sh](config_tasks/task_wsc.sh)
- [config_tasks/task_wsc_generative.sh](config_tasks/task_wsc_generative.sh)
- [configure_data.py](configure_data.py)

</details>



This document describes the configuration system and command-line interface of the GLM (General Language Model) system. It covers how to configure different aspects of the model, data processing, training, and generation through command-line arguments. For information about model architecture, see [Model Architecture](#2), and for details on specific training procedures, see [Training System](#4).

## Overview of the Configuration System

GLM uses a command-line argument-based configuration system implemented through Python's `argparse` library. The system is designed to be modular, where different components of the framework can register their own command-line arguments. This allows for flexible configuration of model architecture, training parameters, data processing, and more.

```mermaid
flowchart TD
    subgraph "Configuration System"
        CLI[Command Line Interface]
        ConfigGroups[Argument Groups]
        DefaultValues[Default Values]
        ArgParse[Argument Parsing]
        EnvVars[Environment Variables]
    end
    
    CLI --> ArgParse
    ConfigGroups --> ArgParse
    DefaultValues --> ArgParse
    EnvVars --> ArgParse
    
    ArgParse --> Configuration

    Configuration --> ModelConfig[Model Configuration]
    Configuration --> TrainingConfig[Training Configuration]
    Configuration --> DataConfig[Data Configuration]
    Configuration --> EvalConfig[Evaluation Configuration]
    Configuration --> FP16Config[Mixed Precision Configuration]
    Configuration --> DistributedConfig[Distributed Training Configuration]
    Configuration --> FinetuneConfig[Fine-tuning Configuration]
    Configuration --> GenerationConfig[Generation Configuration]
    
    ModelConfig --> Model[Model Instantiation]
    TrainingConfig --> Trainer[Training Process]
    DataConfig --> DataLoader[Data Loading]
    EvalConfig --> Evaluator[Evaluation Process]
    FP16Config --> Optimizer[Optimizer Setup]
    DistributedConfig --> DistTraining[Distributed Training]
    FinetuneConfig --> TaskSpecific[Task-Specific Adaptation]
    GenerationConfig --> Generator[Text Generation]
```

Sources: [arguments.py:16-24]()

## Command-line Argument Structure

The configuration system is organized into several argument groups, each responsible for a specific aspect of the model or training process:

| Argument Group | Purpose | Main Function |
|----------------|---------|--------------|
| Model Configuration | Configure model architecture and size | `add_model_config_args` |
| FP16 Configuration | Configure mixed precision training | `add_fp16_config_args` |
| Training Configuration | Configure training process | `add_training_args` |
| Evaluation Configuration | Configure evaluation process | `add_evaluation_args` |
| Text Generation | Configure text generation | `add_text_generate_args` |
| Data Configuration | Configure data loading and processing | `add_data_args` |
| Fine-tuning Configuration | Configure fine-tuning for specific tasks | `add_finetune_config_args` |

Sources: [arguments.py:26-395]()

### Accessing Command-line Arguments

To access the command-line interface, you typically use the `get_args()` function which:
1. Creates the argument parser
2. Adds all argument groups
3. Parses the command-line arguments
4. Performs additional processing and validation

```mermaid
flowchart LR
    subgraph "get_args() Function"
        CreateParser["Create Parser"]
        AddGroups["Add Argument Groups"]
        ParseArgs["Parse Arguments"]
        ProcessArgs["Process & Validate"]
    end
    
    CreateParser --> AddGroups
    AddGroups --> ParseArgs
    ParseArgs --> ProcessArgs
    
    subgraph "Argument Groups"
        ModelArgs["Model Arguments"]
        FP16Args["FP16 Arguments"]
        TrainArgs["Training Arguments"]
        EvalArgs["Evaluation Arguments"]
        GenArgs["Generation Arguments"]
        DataArgs["Data Arguments"]
        FinetuneArgs["Finetune Arguments"]
        DSArgs["DeepSpeed Arguments"]
    end
    
    AddGroups --> ModelArgs
    AddGroups --> FP16Args
    AddGroups --> TrainArgs
    AddGroups --> EvalArgs
    AddGroups --> GenArgs
    AddGroups --> DataArgs
    AddGroups --> FinetuneArgs
    AddGroups --> DSArgs
    
    ProcessArgs --> ReturnArgs["Return Args"]
```

Sources: [arguments.py:398-468]()

## Model Configuration Arguments

Model configuration arguments control the architecture and size of the GLM model.

| Argument | Description | Default |
|----------|-------------|---------|
| `--transformer-xl` | Use Transformer-XL architecture | False |
| `--pretrained-bert` | Use pretrained BERT model | False |
| `--encoder-decoder` | Use encoder-decoder architecture | False |
| `--hidden-size` | Size of hidden layers | 1024 |
| `--num-attention-heads` | Number of attention heads | 16 |
| `--num-layers` | Number of transformer layers | 24 |
| `--max-position-embeddings` | Maximum sequence length | 512 |
| `--vocab-size` | Vocabulary size | 30522 |
| `--attention-dropout` | Dropout rate for attention | 0.1 |
| `--hidden-dropout` | Dropout rate for hidden state | 0.1 |

Sources: [arguments.py:26-74]()

## Training Configuration Arguments

Training configuration arguments control the training process, including optimization parameters, checkpointing, and distributed training.

### Learning Rate and Optimization

| Argument | Description | Default |
|----------|-------------|---------|
| `--batch-size` | Batch size per GPU | 4 |
| `--gradient-accumulation-steps` | Number of accumulation steps | 1 |
| `--lr` | Learning rate | 1.0e-4 |
| `--weight-decay` | Weight decay coefficient | 0.01 |
| `--clip-grad` | Gradient clipping value | 1.0 |
| `--lr-decay-style` | LR decay style (linear, cosine, etc.) | linear |
| `--warmup` | Warmup ratio | 0.01 |
| `--epochs` | Number of training epochs | None |
| `--train-iters` | Number of training iterations | 0 |

### Checkpointing and Logging

| Argument | Description | Default |
|----------|-------------|---------|
| `--save` | Directory to save checkpoints | None |
| `--save-interval` | Number of iterations between saves | 5000 |
| `--save-epoch` | Number of epochs between saves | 1 |
| `--log-interval` | Number of iterations between logs | 100 |
| `--load` | Path to load checkpoint from | None |
| `--finetune` | Load model for fine-tuning | False |
| `--no-save-optim` | Don't save optimizer state | False |
| `--no-save-rng` | Don't save RNG state | False |

### BlockLM Training Arguments

| Argument | Description | Default |
|----------|-------------|---------|
| `--block-lm` | Use BlockLM pre-training | False |
| `--masked-lm` | Use masked language modeling | False |
| `--bert-prob` | Probability of masked spans | 0.5 |
| `--gap-sentence-prob` | Probability of gap sentences | 0.0 |
| `--avg-block-length` | Average block length for masking | 3 |
| `--short-seq-prob` | Probability of shorter sequences | 0.0 |

Sources: [arguments.py:107-218](), [blocklm_utils.py:30-74]()

## Mixed Precision (FP16) Configuration Arguments

Mixed precision arguments control how FP16 (half-precision) training is performed.

| Argument | Description | Default |
|----------|-------------|---------|
| `--fp16` | Enable FP16 training | False |
| `--fp32-embedding` | Keep embeddings in FP32 | False |
| `--fp32-layernorm` | Keep layer norm in FP32 | False |
| `--loss-scale` | Static loss scaling factor | None |
| `--loss-scale-window` | Window for dynamic loss scaling | 1000 |
| `--min-scale` | Minimum loss scale | 1 |

Sources: [arguments.py:78-103]()

## Evaluation Configuration Arguments

Evaluation arguments control how model evaluation is performed during training.

| Argument | Description | Default |
|----------|-------------|---------|
| `--eval-batch-size` | Batch size for evaluation | Same as `--batch-size` |
| `--eval-iters` | Number of evaluation iterations | 100 |
| `--eval-interval` | Number of iterations between evaluations | 1000 |
| `--eval-epoch` | Number of epochs between evaluations | 1 |
| `--eval-seq-length` | Maximum sequence length for evaluation | Same as `--seq-length` |
| `--overlapping-eval` | Sliding window for evaluation | 32 |

Sources: [arguments.py:221-245]()

## Text Generation Configuration Arguments

Text generation arguments control how text is generated from the model.

| Argument | Description | Default |
|----------|-------------|---------|
| `--temperature` | Sampling temperature | 1.0 |
| `--top-p` | Nucleus sampling probability threshold | 0.0 |
| `--top-k` | Top-k sampling threshold | 0 |
| `--out-seq-length` | Maximum output sequence length | 256 |
| `--num-beams` | Number of beams for beam search | 1 |
| `--length-penalty` | Length penalty for beam search | 0.0 |
| `--no-repeat-ngram-size` | Size of n-grams to avoid repeating | 0 |
| `--min-tgt-length` | Minimum target length | 0 |

Sources: [arguments.py:248-262]()

## Data Configuration Arguments

Data configuration arguments control how data is loaded and processed for training and evaluation.

### Data Sources and Formats

| Argument | Description | Default |
|----------|-------------|---------|
| `--train-data` | List of training data files/paths | None |
| `--valid-data` | List of validation data files/paths | None |
| `--test-data` | List of test data files/paths | None |
| `--data-dir` | Base directory for data files | None |
| `--split` | Proportions for train/valid/test split | 1000,1,1 |
| `--loose-json` | Use loose JSON format | False |

### Sequence and Processing Options

| Argument | Description | Default |
|----------|-------------|---------|
| `--seq-length` | Maximum sequence length | 512 |
| `--mem-length` | Memory length to preserve | 0 |
| `--tokenizer-type` | Type of tokenizer to use | BertWordPieceTokenizer |
| `--tokenizer-model-type` | Model type for tokenizer | None |
| `--tokenizer-path` | Path to tokenizer model | tokenizer.model |
| `--shuffle` | Shuffle training data | False |
| `--num-workers` | Number of dataloader workers | 2 |

```mermaid
flowchart TD
    subgraph "Data Configuration Flow"
        CLIArgs["Command Line Arguments"]
        DataConfig["DataConfig"]
        TokenizerPrep["prepare_tokenizer()"]
        MakeLoaders["make_loaders()"]
    end
    
    CLIArgs --> DataConfig
    DataConfig --> TokenizerPrep
    TokenizerPrep --> MakeLoaders
    
    subgraph "Data Loaders Creation"
        MakeDS["make_dataset()"]
        MakeDL["make_data_loader()"]
        BlockStrategy["ConstructBlockStrategy"]
    end
    
    MakeLoaders --> MakeDS
    MakeDS --> MakeDL
    MakeDL --> BlockStrategy
    
    subgraph "Final Data Components"
        Train["Training Loader"]
        Valid["Validation Loader"]
        Test["Test Loader"]
    end
    
    BlockStrategy --> Train
    BlockStrategy --> Valid
    BlockStrategy --> Test
```

Sources: [arguments.py:265-354](), [configure_data.py:17-33](), [configure_data.py:95-118]()

## Fine-tuning Configuration Arguments

Fine-tuning arguments control how the model is adapted to specific downstream tasks.

| Argument | Description | Default |
|----------|-------------|---------|
| `--task` | Task name | None |
| `--load-pretrained` | Path to pretrained model | None |
| `--pool-token` | Token to pool sequence representation | cls |
| `--cloze-eval` | Use cloze-style evaluation | False |
| `--multi-token` | Use multi-token for cloze evaluation | False |
| `--loss-func` | Loss function | cross_entropy |
| `--pattern-id` | Pattern ID for prompt | 0 |
| `--continuous-prompt` | Use continuous prompt | False |
| `--num-prompt-tokens` | Number of prompt tokens | 0 |
| `--freeze-transformer` | Freeze transformer parameters | False |

Sources: [arguments.py:357-394]()

## Task Configuration Scripts

GLM provides task-specific configuration scripts in the `config_tasks` directory. These scripts set default parameters for different tasks:

### SuperGLUE Tasks

The following scripts configure GLM for different SuperGLUE benchmark tasks:

| Task | Script | Description |
|------|--------|-------------|
| RTE | task_rte.sh | Recognizing Textual Entailment |
| BoolQ | task_boolq.sh | Boolean Questions |
| CB | task_cb.sh | CommitmentBank |
| COPA | task_copa.sh | Choice of Plausible Alternatives |
| WSC | task_wsc.sh | Winograd Schema Challenge |
| ReCoRD | task_record.sh | Reading Comprehension with Commonsense Reasoning |
| MultiRC | task_multirc.sh | Multi-Sentence Reading Comprehension |
| WiC | task_wic.sh | Word-in-Context |

### Sequence-to-Sequence Tasks

The following scripts configure GLM for sequence-to-sequence tasks:

| Task | Script | Description |
|------|--------|-------------|
| CNN/DailyMail | seq_cnndm.sh | Summarization (CNN/DailyMail) |
| XSum | seq_xsum.sh | Extreme Summarization |
| Gigaword | seq_gigaword.sh | Headline Generation |
| SQuAD | seq_squad_generation.sh | Question Generation |
| Text Customization | seq_customization.sh | Text Customization |

Sources: [config_tasks/task_record.sh](), [config_tasks/task_multirc.sh](), [config_tasks/task_wic.sh](), [config_tasks/task_rte.sh](), [config_tasks/task_copa.sh](), [config_tasks/task_wsc.sh](), [config_tasks/task_boolq.sh](), [config_tasks/task_cb.sh](), [config_tasks/seq_cnndm_org.sh](), [config_tasks/seq_xsum.sh](), [config_tasks/seq_gigaword.sh](), [config_tasks/seq_squad_generation.sh](), [config_tasks/seq_customization.sh]()

## Command Usage Pattern

The typical pattern for using GLM's command-line interface involves:

1. Defining task-specific parameters in a shell script
2. Running a main Python script with these parameters
3. Optionally overriding parameters with additional command-line arguments

```mermaid
flowchart LR
    subgraph "Command Execution Flow"
        TaskScript["Task Script (.sh)"]
        PythonScript["Python Script (train.py, finetune.py, etc.)"]
        ArgumentParser["get_args() Function"]
        ConfiguredModel["Configured Model"]
    end
    
    TaskScript -->|"Environment Variables"| PythonScript
    PythonScript -->|"Call"| ArgumentParser
    ArgumentParser -->|"Return Args"| ConfiguredModel
    
    subgraph "Configuration Components"
        ModelParams["Model Parameters"]
        TrainingParams["Training Parameters"]
        TaskParams["Task Parameters"]
        DataParams["Data Parameters"]
    end
    
    TaskScript --> ModelParams
    TaskScript --> TrainingParams
    TaskScript --> TaskParams
    TaskScript --> DataParams
    
    ModelParams --> ArgumentParser
    TrainingParams --> ArgumentParser
    TaskParams --> ArgumentParser
    DataParams --> ArgumentParser
```

### Example Command Structure

Here's an example of the command structure for fine-tuning GLM on the RTE task:

```bash
# Set task-specific parameters
TASK_NAME=RTE
DATA_PATH="/path/to/RTE"
MAX_SEQ_LEN=256
LR=1e-5
EPOCHS=50

# Common arguments for training
TRAIN_ARGS="--lr-decay-style linear \
            --warmup 0.1 \
            --weight-decay 1.0e-1 \
            --pattern-id 0"

# Common arguments for logging and evaluation
COMMON_ARGS="--save-interval 10000 \
             --log-interval 50 \
             --eval-interval 1000 \
             --eval-iters 100"

# Execute the main script with all arguments
python finetune_superglue.py \
       --task $TASK_NAME \
       --data-dir $DATA_PATH \
       --seq-length $MAX_SEQ_LEN \
       --batch-size 16 \
       --epochs $EPOCHS \
       --lr $LR \
       $TRAIN_ARGS \
       $COMMON_ARGS
```

Sources: [config_tasks/task_rte.sh]()

## Distributed Training Configuration

GLM supports distributed training across multiple GPUs and nodes. The configuration system automatically detects and configures distributed training environment based on environment variables.

| Argument | Description | Default |
|----------|-------------|---------|
| `--model-parallel-size` | Size of the model parallel group | 1 |
| `--distributed-backend` | Backend for distributed training | nccl |
| `--DDP-impl` | DistributedDataParallel implementation | torch |
| `--local_rank` | Local rank passed from distributed launcher | None |

The system also supports DeepSpeed integration for optimized distributed training:

```mermaid
flowchart TD
    subgraph "Distributed Training Configuration"
        ENV["Environment Variables (RANK, WORLD_SIZE, etc.)"]
        LocalRank["--local_rank Argument"]
        MPIConfig["MPI Configuration"]
    end
    
    ENV --> DistributedSetup
    LocalRank --> DistributedSetup
    MPIConfig --> DistributedSetup
    
    subgraph "Configuration Components"
        DistributedSetup["Distributed Setup"]
        ModelParallel["Model Parallelism"]
        DataParallel["Data Parallelism"]
        DeepSpeed["DeepSpeed Integration"]
    end
    
    DistributedSetup --> ModelParallel
    DistributedSetup --> DataParallel
    DistributedSetup --> DeepSpeed
    
    subgraph "Training Process"
        DistributedTrainer["Distributed Trainer"]
        DistributedOptimizer["Distributed Optimizer"]
        Checkpointing["Distributed Checkpointing"]
    end
    
    ModelParallel --> DistributedTrainer
    DataParallel --> DistributedTrainer
    DeepSpeed --> DistributedTrainer
    DeepSpeed --> DistributedOptimizer
    DistributedTrainer --> Checkpointing
```

The system detects distributed training environment through:
1. Environment variables set by job launchers (e.g., `RANK`, `WORLD_SIZE`)
2. MPI environment (if using DeepSpeed MPI)
3. Local rank passed from distributed launcher

Sources: [arguments.py:417-446](), [arguments.py:471-501]()

## Integration with DeepSpeed

GLM integrates with DeepSpeed for optimized distributed training. DeepSpeed arguments are added to the command-line interface:

```python
# Include DeepSpeed configuration arguments
parser = deepspeed.add_config_arguments(parser)
```

DeepSpeed configuration can be provided through a JSON file with the `--deepspeed_config` argument. The configuration system also extracts key parameters from this file:

```python
if hasattr(args, "deepspeed") and args.deepspeed and args.deepspeed_config is not None:
    with open(args.deepspeed_config) as file:
        deepspeed_config = json.load(file)
    if "train_micro_batch_size_per_gpu" in deepspeed_config:
        args.batch_size = deepspeed_config["train_micro_batch_size_per_gpu"]
    if "gradient_accumulation_steps" in deepspeed_config:
        args.gradient_accumulation_steps = deepspeed_config["gradient_accumulation_steps"]
    # ... more parameter extraction
```

Sources: [arguments.py:410-412](), [arguments.py:455-467]()

## Summary

The GLM configuration system provides a flexible and powerful way to configure all aspects of model architecture, training, evaluation, and inference. By combining command-line arguments with task-specific scripts, it allows for both standardized task configuration and customization for specific research needs.

The system's modular design makes it easy to:
1. Configure model architecture and size
2. Set up training and optimization parameters
3. Configure data loading and processing
4. Set up distributed training across multiple GPUs and nodes
5. Fine-tune for specific downstream tasks

For task-specific configuration details, refer to the scripts in the `config_tasks` directory, which provide optimized configurations for various benchmarks and tasks.

---

