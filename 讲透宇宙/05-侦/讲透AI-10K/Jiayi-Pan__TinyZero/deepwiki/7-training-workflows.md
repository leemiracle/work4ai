<!-- source: DeepWiki mcp.deepwiki.com · repo Jiayi-Pan/TinyZero · page 7 Training Workflows · fetched 2026-11-19 -->

# Training Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [OLD_README.md](OLD_README.md)
- [README.md](README.md)
- [examples/data_preprocess/countdown.py](examples/data_preprocess/countdown.py)
- [examples/data_preprocess/gsm8k.py](examples/data_preprocess/gsm8k.py)
- [examples/sft/gsm8k/run_deepseek_6b7.sh](examples/sft/gsm8k/run_deepseek_6b7.sh)
- [examples/sft/gsm8k/run_gemma_2b.sh](examples/sft/gsm8k/run_gemma_2b.sh)
- [examples/sft/gsm8k/run_gemma_7b.sh](examples/sft/gsm8k/run_gemma_7b.sh)
- [scripts/train_tiny_zero.sh](scripts/train_tiny_zero.sh)
- [tests/verl/utils/dataset/test_rl_dataset.py](tests/verl/utils/dataset/test_rl_dataset.py)
- [tests/verl/utils/dataset/test_rm_dataset.py](tests/verl/utils/dataset/test_rm_dataset.py)
- [tests/verl/utils/dataset/test_sft_dataset.py](tests/verl/utils/dataset/test_sft_dataset.py)
- [verl/trainer/fsdp_sft_trainer.py](verl/trainer/fsdp_sft_trainer.py)
- [verl/utils/reward_score/countdown.py](verl/utils/reward_score/countdown.py)
- [verl/utils/reward_score/gsm8k.py](verl/utils/reward_score/gsm8k.py)

</details>



This page provides end-to-end examples of different training scenarios and use cases supported by TinyZero. It covers the complete workflows from data preparation through model training to evaluation, with detailed code mappings and execution steps.

For configuration details and parameter tuning, see [Configuration System](#6). For understanding the core training components, see [Core Training System](#3).

## Overview

TinyZero supports three primary training workflows, each designed for different use cases and model types:

| Workflow | Purpose | Key Components | Target Models |
|----------|---------|----------------|---------------|
| **TinyZero Countdown Demo** | RL training on countdown arithmetic tasks | PPO + vLLM rollout + rule-based rewards | Qwen2.5-0.5B to 3B |
| **GSM8k Training** | Mathematical reasoning with PPO | PPO + GSM8k dataset + answer extraction | Various LLMs |
| **SFT Training** | Supervised fine-tuning preparation | FSDP + standard SFT loss | Any HuggingFace model |

## Training Workflow Architecture

```mermaid
graph TB
    subgraph "Data Preparation Phase"
        RawData["Raw Dataset<br/>(HuggingFace/Custom)"]
        DataPrep["Data Preprocessing<br/>examples/data_preprocess/"]
        ParquetFiles["Parquet Files<br/>train.parquet, test.parquet"]
    end
    
    subgraph "Training Execution Phase"
        TrainScript["Training Script<br/>scripts/*.sh"]
        MainTrainer["Main Trainer<br/>verl.trainer.main_ppo<br/>verl.trainer.fsdp_sft_trainer"]
        ConfigSystem["Hydra Config<br/>config/*.yaml"]
    end
    
    subgraph "Distributed Training Phase"
        RayTrainer["RayPPOTrainer<br/>Distributed Orchestrator"]
        Workers["Worker Groups<br/>Actor/Critic/Rollout"]
        Backends["Training Backends<br/>FSDP/Megatron/vLLM"]
    end
    
    subgraph "Evaluation Phase"
        RewardFn["Reward Functions<br/>verl.utils.reward_score/"]
        Tracking["Experiment Tracking<br/>wandb/mlflow"]
        Checkpoints["Model Checkpoints<br/>Local/HDFS Storage"]
    end
    
    RawData --> DataPrep
    DataPrep --> ParquetFiles
    ParquetFiles --> TrainScript
    TrainScript --> MainTrainer
    ConfigSystem --> MainTrainer
    MainTrainer --> RayTrainer
    RayTrainer --> Workers
    Workers --> Backends
    Backends --> RewardFn
    RewardFn --> Tracking
    Tracking --> Checkpoints
```

Sources: [README.md:1-115](), [scripts/train_tiny_zero.sh:1-32](), [verl/trainer/fsdp_sft_trainer.py:1-370]()

## TinyZero Countdown Demo Workflow

The countdown demo represents the core TinyZero training workflow, implementing reinforcement learning for arithmetic reasoning tasks.

### Data Preparation

The countdown task generates problems where models must create equations using given numbers to reach a target value.

```mermaid
graph LR
    subgraph "gen_dataset Function"
        GenParams["Parameters<br/>num_samples, num_operands<br/>max_target, operations"]
        GenLoop["Generation Loop<br/>for _ in range(num_samples)"]
        GenTarget["target = randint(1, max_target)"]
        GenNumbers["numbers = [randint(min, max)]"]
        GenTuple["(target, numbers) tuple"]
    end
    
    subgraph "make_prefix Function"
        PrefixInput["Input: dp, template_type"]
        BaseTemplate["base template<br/>conversation format"]
        QwenTemplate["qwen-instruct template<br/>chat format"]
        PrefixOutput["formatted prompt string"]
    end
    
    subgraph "Dataset Processing"
        RawDataset["Countdown-Tasks-3to4<br/>HuggingFace Dataset"]
        MapFunction["make_map_fn<br/>process_fn"]
        FinalDataset["train.parquet<br/>test.parquet"]
    end
    
    GenParams --> GenLoop
    GenLoop --> GenTarget
    GenTarget --> GenNumbers
    GenNumbers --> GenTuple
    
    PrefixInput --> BaseTemplate
    PrefixInput --> QwenTemplate
    BaseTemplate --> PrefixOutput
    QwenTemplate --> PrefixOutput
    
    RawDataset --> MapFunction
    MapFunction --> FinalDataset
```

**Key Functions:**
- `gen_dataset()` [examples/data_preprocess/countdown.py:15-51](): Generates random countdown problems
- `make_prefix()` [examples/data_preprocess/countdown.py:53-66](): Creates prompt templates for base and instruct models
- `make_map_fn()` [examples/data_preprocess/countdown.py:94-118](): Processes dataset into required format

Sources: [examples/data_preprocess/countdown.py:1-132]()

### Training Execution

The training script orchestrates the complete PPO training pipeline through environment variables and Hydra configuration.

```mermaid
graph TB
    subgraph "Environment Setup"
        EnvVars["Environment Variables<br/>N_GPUS, BASE_MODEL<br/>DATA_DIR, ROLLOUT_TP_SIZE<br/>EXPERIMENT_NAME"]
        TrainScript["train_tiny_zero.sh<br/>Bash Script"]
    end
    
    subgraph "Hydra Configuration"
        DataConfig["Data Configuration<br/>train_files, val_files<br/>batch_size, max_length"]
        ModelConfig["Model Configuration<br/>actor_rollout_ref.model.path<br/>critic.model.path"]
        TrainerConfig["Trainer Configuration<br/>n_gpus_per_node, total_epochs<br/>project_name, logger"]
    end
    
    subgraph "PPO Training"
        MainPPO["verl.trainer.main_ppo<br/>Entry Point"]
        RayPPOTrainer["RayPPOTrainer<br/>Distributed Coordinator"]
        WorkerGroups["Worker Groups<br/>ActorRolloutRefWorker<br/>CriticWorker"]
    end
    
    EnvVars --> TrainScript
    TrainScript --> DataConfig
    TrainScript --> ModelConfig
    TrainScript --> TrainerConfig
    
    DataConfig --> MainPPO
    ModelConfig --> MainPPO
    TrainerConfig --> MainPPO
    
    MainPPO --> RayPPOTrainer
    RayPPOTrainer --> WorkerGroups
```

**Key Command Structure:**
```bash
python3 -m verl.trainer.main_ppo \
    data.train_files=$DATA_DIR/train.parquet \
    actor_rollout_ref.model.path=$BASE_MODEL \
    critic.model.path=$BASE_MODEL \
    trainer.n_gpus_per_node=$N_GPUS \
    trainer.experiment_name=$EXPERIMENT_NAME
```

Sources: [scripts/train_tiny_zero.sh:1-32](), [README.md:44-99]()

### Reward Scoring System

The countdown reward system evaluates model outputs through equation parsing, validation, and evaluation.

```mermaid
graph TB
    subgraph "extract_solution Function"
        SolutionInput["solution_str<br/>Model Output"]
        AssistantSplit["Split on 'Assistant:' or<br/>'<|im_start|>assistant'"]
        AnswerPattern["Regex: r'<answer>(.*?)</answer>'"]
        ExtractedEq["extracted equation<br/>or None"]
    end
    
    subgraph "validate_equation Function"
        ValidationInput["equation_str<br/>available_numbers"]
        NumExtract["Extract numbers<br/>re.findall(r'\\d+')"]
        NumCheck["Check: numbers_in_eq<br/>== available_numbers"]
        ValidationResult["boolean validation"]
    end
    
    subgraph "evaluate_equation Function"
        EvalInput["equation_str"]
        SafetyCheck["Regex check<br/>r'^[\\d+\\-*/().\\s]+$'"]
        SafeEval["eval() with<br/>restricted globals"]
        EvalResult["result or None"]
    end
    
    subgraph "compute_score Function"
        ScoreInput["solution_str<br/>ground_truth"]
        ScoreLogic["Score Logic<br/>correct: 1.0<br/>format: 0.1<br/>invalid: 0.0"]
        FinalScore["final score"]
    end
    
    SolutionInput --> AssistantSplit
    AssistantSplit --> AnswerPattern
    AnswerPattern --> ExtractedEq
    
    ValidationInput --> NumExtract
    NumExtract --> NumCheck
    NumCheck --> ValidationResult
    
    EvalInput --> SafetyCheck
    SafetyCheck --> SafeEval
    SafeEval --> EvalResult
    
    ExtractedEq --> ScoreInput
    ValidationResult --> ScoreInput
    EvalResult --> ScoreInput
    ScoreInput --> ScoreLogic
    ScoreLogic --> FinalScore
```

**Scoring Logic:**
- **Correct answer**: 1.0 (equation evaluates to target using exact numbers)
- **Format score**: 0.1 (valid format but wrong answer)
- **Invalid**: 0.0 (no extractable equation or invalid format)

Sources: [verl/utils/reward_score/countdown.py:1-111]()

## GSM8k Training Workflow

The GSM8k workflow demonstrates mathematical reasoning training with step-by-step solution evaluation.

### Data Processing

```mermaid
graph LR
    subgraph "GSM8k Dataset"
        OriginalData["openai/gsm8k<br/>HuggingFace Dataset"]
        QuestionField["question field"]
        AnswerField["answer field"]
    end
    
    subgraph "extract_solution Function"
        AnswerRaw["answer string<br/>with #### format"]
        RegexExtract["re.search<br/>'#### (\\\\-?[0-9\\\\.\\\\,]+)'"]
        CleanSolution["remove commas<br/>extract number"]
    end
    
    subgraph "Data Transformation"
        ProcessFn["process_fn<br/>in make_map_fn"]
        PromptFormat["question + instruction"]
        RewardFormat["rule-based reward<br/>with ground_truth"]
        ParquetOutput["train.parquet<br/>test.parquet"]
    end
    
    OriginalData --> QuestionField
    OriginalData --> AnswerField
    AnswerField --> AnswerRaw
    AnswerRaw --> RegexExtract
    RegexExtract --> CleanSolution
    
    QuestionField --> ProcessFn
    CleanSolution --> ProcessFn
    ProcessFn --> PromptFormat
    ProcessFn --> RewardFormat
    RewardFormat --> ParquetOutput
```

**Key Processing Steps:**
- Extract numerical answers from `#### format` [examples/data_preprocess/gsm8k.py:26-31]()
- Add instruction following prompt [examples/data_preprocess/gsm8k.py:49]()
- Structure for rule-based reward evaluation [examples/data_preprocess/gsm8k.py:68-71]()

Sources: [examples/data_preprocess/gsm8k.py:1-96]()

### Reward Evaluation

```mermaid
graph TB
    subgraph "GSM8k Reward System"
        RewardInput["solution_str<br/>ground_truth<br/>method (strict/flexible)"]
        StrictMethod["Strict Method<br/>re.search('#### (\\\\-?[0-9\\\\.\\\\,]+)')<br/>exact format required"]
        FlexibleMethod["Flexible Method<br/>re.findall('(\\\\-?[0-9\\\\.\\\\,]+)')<br/>last valid number"]
        ScoreLogic["Score Computation<br/>exact match: score (1.0)<br/>no match: format_score (0.0)"]
    end
    
    RewardInput --> StrictMethod
    RewardInput --> FlexibleMethod
    StrictMethod --> ScoreLogic
    FlexibleMethod --> ScoreLogic
```

**Evaluation Methods:**
- **Strict**: Requires exact `#### number` format [verl/utils/reward_score/gsm8k.py:21-28]()
- **Flexible**: Extracts last valid number from response [verl/utils/reward_score/gsm8k.py:29-41]()

Sources: [verl/utils/reward_score/gsm8k.py:1-63]()

## SFT Training Workflow

The SFT (Supervised Fine-Tuning) workflow provides traditional supervised learning for model preparation before RL training.

### FSDP Training Architecture

```mermaid
graph TB
    subgraph "FSDPSFTTrainer Class"
        InitMethod["__init__<br/>config, device_mesh"]
        BuildTokenizer["_build_tokenizer<br/>from local_model_path"]
        BuildDataloader["_build_dataloader<br/>SFTDataset + DistributedSampler"]
        BuildModel["_build_model_optimizer<br/>FSDP + AdamW + LRScheduler"]
    end
    
    subgraph "Training Loop"
        TrainingStep["training_step<br/>micro_batch processing"]
        ComputeLoss["_compute_loss<br/>CrossEntropyLoss + loss_mask"]
        ValidationStep["validation_step<br/>eval mode"]
        SaveCheckpoint["save_checkpoint<br/>FullStateDictConfig"]
    end
    
    subgraph "Data Processing"
        SFTDataset["SFTDataset<br/>parquet_files, tokenizer"]
        DataLoader["DataLoader<br/>DistributedSampler"]
        TensorDict["TensorDict<br/>batch processing"]
    end
    
    InitMethod --> BuildTokenizer
    BuildTokenizer --> BuildDataloader
    BuildDataloader --> BuildModel
    BuildModel --> TrainingStep
    
    TrainingStep --> ComputeLoss
    ComputeLoss --> ValidationStep
    ValidationStep --> SaveCheckpoint
    
    SFTDataset --> DataLoader
    DataLoader --> TensorDict
    TensorDict --> TrainingStep
```

**Key Components:**
- `FSDPSFTTrainer` [verl/trainer/fsdp_sft_trainer.py:58-350](): Main training class
- `SFTDataset` [verl/trainer/fsdp_sft_trainer.py:95-111](): Dataset handling
- FSDP configuration [verl/trainer/fsdp_sft_trainer.py:184-193](): Distributed training setup

### Training Scripts

The SFT training scripts demonstrate different model configurations:

| Script | Model | Key Parameters |
|--------|-------|----------------|
| `run_gemma_2b.sh` | google/gemma-2b-it | 2-4 GPUs, micro_batch_size=8 |
| `run_gemma_7b.sh` | google/gemma-1.1-7b-it | Multi-GPU, 4 epochs |
| `run_deepseek_6b7.sh` | deepseek-ai/deepseek-coder-6.7b-instruct | 4 epochs, GSM8k focus |

**Common Pattern:**
```bash
torchrun --standalone --nnodes=1 --nproc_per_node=$nproc_per_node \
    -m verl.trainer.fsdp_sft_trainer \
    data.train_files=$HOME/data/gsm8k/train.parquet \
    data.val_files=$HOME/data/gsm8k/test.parquet \
    model.partial_pretrain=MODEL_PATH \
    trainer.total_epochs=EPOCHS
```

Sources: [verl/trainer/fsdp_sft_trainer.py:1-370](), [examples/sft/gsm8k/run_gemma_2b.sh:1-31](), [examples/sft/gsm8k/run_gemma_7b.sh:1-19](), [examples/sft/gsm8k/run_deepseek_6b7.sh:1-19]()

## Workflow Comparison

| Aspect | TinyZero Countdown | GSM8k Training | SFT Training |
|--------|-------------------|----------------|--------------|
| **Algorithm** | PPO Reinforcement Learning | PPO Reinforcement Learning | Supervised Fine-Tuning |
| **Data Format** | Custom countdown problems | Mathematical word problems | Question-answer pairs |
| **Reward Signal** | Rule-based equation validation | Answer extraction matching | Cross-entropy loss |
| **Distributed Backend** | Ray + FSDP/Megatron | Ray + FSDP/Megatron | FSDP only |
| **Inference Backend** | vLLM for rollouts | vLLM for rollouts | Not applicable |
| **Primary Use Case** | Arithmetic reasoning demo | Mathematical reasoning | Model preparation |

Sources: [README.md:1-115](), [scripts/train_tiny_zero.sh:1-32](), [verl/trainer/fsdp_sft_trainer.py:1-370]()

---

