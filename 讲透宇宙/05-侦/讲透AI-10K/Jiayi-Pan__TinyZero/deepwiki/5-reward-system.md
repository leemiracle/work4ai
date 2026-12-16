<!-- source: DeepWiki mcp.deepwiki.com · repo Jiayi-Pan/TinyZero · page 5 Reward System · fetched 2026-11-19 -->

# Reward System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [OLD_README.md](OLD_README.md)
- [README.md](README.md)
- [examples/data_preprocess/arth.py](examples/data_preprocess/arth.py)
- [examples/data_preprocess/countdown.py](examples/data_preprocess/countdown.py)
- [examples/data_preprocess/gsm8k.py](examples/data_preprocess/gsm8k.py)
- [examples/data_preprocess/multiply.py](examples/data_preprocess/multiply.py)
- [examples/sft/gsm8k/run_deepseek_6b7.sh](examples/sft/gsm8k/run_deepseek_6b7.sh)
- [examples/sft/gsm8k/run_gemma_2b.sh](examples/sft/gsm8k/run_gemma_2b.sh)
- [examples/sft/gsm8k/run_gemma_7b.sh](examples/sft/gsm8k/run_gemma_7b.sh)
- [scripts/train_tiny_zero.sh](scripts/train_tiny_zero.sh)
- [tests/verl/utils/dataset/test_sft_dataset.py](tests/verl/utils/dataset/test_sft_dataset.py)
- [verl/trainer/main_ppo.py](verl/trainer/main_ppo.py)
- [verl/utils/dataset/rl_dataset.py](verl/utils/dataset/rl_dataset.py)
- [verl/utils/reward_score/countdown.py](verl/utils/reward_score/countdown.py)
- [verl/utils/reward_score/gsm8k.py](verl/utils/reward_score/gsm8k.py)
- [verl/utils/reward_score/multiply.py](verl/utils/reward_score/multiply.py)

</details>



The Reward System in TinyZero provides a flexible framework for computing reward scores during PPO training. It supports both rule-based and model-based reward computation, with built-in implementations for mathematical reasoning tasks including countdown, GSM8K, and arithmetic operations. The system is designed to be extensible, allowing easy addition of new reward functions for different tasks and datasets.

For information about the broader PPO training framework that uses this reward system, see [Core Training System](#3). For details on how to configure reward functions in training runs, see [Configuration System](#6).

## Architecture Overview

The reward system operates as a middleware layer between the PPO trainer and the actual reward computation logic. It receives decoded model responses and returns reward scores that guide the reinforcement learning process.

### Reward System Integration

```mermaid
graph TB
    subgraph "PPO Training Flow"
        RayTrainer["RayPPOTrainer"]
        ActorWorker["ActorRolloutRefWorker"]
        RewardMgr["RewardManager"]
    end
    
    subgraph "Reward Functions"
        SelectFn["_select_rm_score_fn()"]
        CountdownFn["countdown.compute_score()"]
        GSM8KFn["gsm8k.compute_score()"]
        MultiplyFn["multiply.compute_score()"]
        MathFn["math.compute_score()"]
    end
    
    subgraph "Data Processing"
        DataProto["DataProto"]
        Tokenizer["tokenizer.decode()"]
        GroundTruth["ground_truth metadata"]
    end
    
    RayTrainer --> ActorWorker
    ActorWorker --> RewardMgr
    RewardMgr --> DataProto
    RewardMgr --> Tokenizer
    RewardMgr --> SelectFn
    
    SelectFn --> CountdownFn
    SelectFn --> GSM8KFn
    SelectFn --> MultiplyFn
    SelectFn --> MathFn
    
    DataProto --> GroundTruth
    GroundTruth --> CountdownFn
    GroundTruth --> GSM8KFn
    GroundTruth --> MultiplyFn
    GroundTruth --> MathFn
```

Sources: [verl/trainer/main_ppo.py:37-91](), [verl/trainer/main_ppo.py:24-34]()

## RewardManager

The `RewardManager` class serves as the central orchestrator for reward computation. It handles tokenization, reward function selection, and score computation for batches of model responses.

### Core Implementation

```mermaid
graph LR
    subgraph "RewardManager.__call__()"
        Input["DataProto data"]
        CheckRM["Check existing rm_scores"]
        InitTensor["Initialize reward_tensor"]
        IterateData["Iterate over data items"]
        DecodeSeq["Decode sequences"]
        SelectRM["Select reward function"]
        ComputeScore["Compute score"]
        UpdateTensor["Update reward_tensor"]
    end
    
    Input --> CheckRM
    CheckRM --> InitTensor
    InitTensor --> IterateData
    IterateData --> DecodeSeq
    DecodeSeq --> SelectRM
    SelectRM --> ComputeScore
    ComputeScore --> UpdateTensor
    UpdateTensor --> IterateData
```

The `RewardManager` constructor takes a tokenizer and a `num_examine` parameter that controls how many decoded responses are printed to the console for debugging purposes.

Key responsibilities:
- Extract prompt and response token sequences from `DataProto`
- Decode sequences using the tokenizer
- Route to appropriate reward function based on data source
- Apply reward scores to the final token of each response
- Handle batch processing efficiently

Sources: [verl/trainer/main_ppo.py:37-91]()

## Task-Specific Reward Functions

The reward system includes several built-in reward functions for different mathematical reasoning tasks. Each function follows a consistent interface pattern.

### Function Selection Logic

```mermaid
graph TD
    DataSource["data_source"]
    SelectFn["_select_rm_score_fn()"]
    
    CountdownCheck{"'countdown' in data_source?"}
    GSM8KCheck{"data_source == 'openai/gsm8k'?"}
    MathCheck{"data_source == 'lighteval/MATH'?"}
    MultiplyCheck{"'multiply' or 'arithmetic' in data_source?"}
    
    CountdownFn["countdown.compute_score"]
    GSM8KFn["gsm8k.compute_score"]
    MathFn["math.compute_score"]
    MultiplyFn["multiply.compute_score"]
    NotImplemented["NotImplementedError"]
    
    DataSource --> SelectFn
    SelectFn --> CountdownCheck
    CountdownCheck -->|Yes| CountdownFn
    CountdownCheck -->|No| GSM8KCheck
    GSM8KCheck -->|Yes| GSM8KFn
    GSM8KCheck -->|No| MathCheck
    MathCheck -->|Yes| MathFn
    MathCheck -->|No| MultiplyCheck
    MultiplyCheck -->|Yes| MultiplyFn
    MultiplyCheck -->|No| NotImplemented
```

Sources: [verl/trainer/main_ppo.py:24-34]()

### Countdown Task Reward

The countdown task reward function evaluates mathematical equations where models must use given numbers to reach a target value.

#### Countdown Scoring Pipeline

```mermaid
graph TB
    SolutionStr["solution_str"]
    ExtractSol["extract_solution()"]
    ValidateEq["validate_equation()"]
    EvaluateEq["evaluate_equation()"]
    ComputeScore["compute_score()"]
    
    AnswerTag["Extract <answer> tags"]
    CheckNums["Check number usage"]
    SafeEval["Safe arithmetic evaluation"]
    ScoreResult["Return score"]
    
    SolutionStr --> ExtractSol
    ExtractSol --> AnswerTag
    AnswerTag --> ValidateEq
    ValidateEq --> CheckNums
    CheckNums --> EvaluateEq
    EvaluateEq --> SafeEval
    SafeEval --> ComputeScore
    ComputeScore --> ScoreResult
```

The countdown reward function implements a three-stage evaluation process:

1. **Solution Extraction**: Parses the model response to extract the equation from `<answer>` tags
2. **Equation Validation**: Ensures the equation uses only the provided numbers, each exactly once
3. **Equation Evaluation**: Safely evaluates the arithmetic expression and checks against the target

Scoring scheme:
- **1.0**: Correct equation that evaluates to the target
- **0.1**: Valid format but incorrect result or number usage
- **0.0**: Invalid format or unparseable equation

Sources: [verl/utils/reward_score/countdown.py:7-111]()

### GSM8K Reward

The GSM8K reward function evaluates mathematical word problem solutions that follow the GSM8K format with `#### answer` formatting.

#### GSM8K Implementation

| Method | Description | Format Requirement |
|--------|-------------|-------------------|
| `strict` | Requires exact `#### number` format | Tests model formatting compliance |
| `flexible` | Extracts last number from response | More lenient parsing |

The function supports configurable scoring with separate scores for format compliance and correctness.

Sources: [verl/utils/reward_score/gsm8k.py:18-63]()

### Arithmetic Operations Reward

The multiplication and arithmetic reward functions handle basic arithmetic operations with `<answer>` tag formatting.

Key features:
- Extracts integer answers from `<answer>` tags
- Handles multiplication, addition, and subtraction
- Provides format scores for valid structure with incorrect answers

Sources: [verl/utils/reward_score/multiply.py:5-59]()

## Data Integration

The reward system integrates with the data preprocessing pipeline through standardized metadata formats in parquet files.

### Data Format Requirements

Each dataset entry must include:

```python
{
    "data_source": "countdown",  # Used for reward function selection
    "prompt": [{"role": "user", "content": "..."}],
    "reward_model": {
        "style": "rule",
        "ground_truth": {
            "target": 42,
            "numbers": [1, 2, 3, 4, 5, 6]
        }
    }
}
```

### Data Processing Pipeline

```mermaid
graph LR
    subgraph "Data Preprocessing"
        RawData["Raw Dataset"]
        GenSamples["Generate samples"]
        MakePrefix["Format prompts"]
        AddMetadata["Add reward metadata"]
    end
    
    subgraph "Training Data"
        ParquetFiles["train.parquet, test.parquet"]
        DataProto["DataProto objects"]
        RewardMgr["RewardManager"]
    end
    
    RawData --> GenSamples
    GenSamples --> MakePrefix
    MakePrefix --> AddMetadata
    AddMetadata --> ParquetFiles
    ParquetFiles --> DataProto
    DataProto --> RewardMgr
```

Sources: [examples/data_preprocess/countdown.py:94-118](), [verl/utils/dataset/rl_dataset.py:120-152]()

## Extension Points

The reward system is designed for easy extension with new reward functions and task types.

### Adding New Reward Functions

1. **Implement the reward function** with the standard interface:
   ```python
   def compute_score(solution_str, ground_truth, method='strict', format_score=0.1, score=1.0):
       # Implementation
       pass
   ```

2. **Update the selection function** in `_select_rm_score_fn()` to include your new data source pattern

3. **Prepare data** with appropriate `data_source` and `ground_truth` metadata

### Model-Based Rewards

The system supports model-based reward computation through the `RewardModelWorker` when `config.reward_model.enable=True`. This allows integration of learned reward models alongside rule-based functions.

Sources: [verl/trainer/main_ppo.py:164-173]()

---

