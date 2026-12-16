<!-- source: DeepWiki mcp.deepwiki.com · repo rllm-org/rllm · page 6 Data Management · fetched 2026-11-13 -->

# Data Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rllm/data/dataset_types.py](rllm/data/dataset_types.py)
- [rllm/data/utils.py](rllm/data/utils.py)
- [rllm/rewards/__init__.py](rllm/rewards/__init__.py)
- [rllm/rewards/code_reward.py](rllm/rewards/code_reward.py)
- [rllm/rewards/math_reward.py](rllm/rewards/math_reward.py)
- [rllm/rewards/reward_types.py](rllm/rewards/reward_types.py)
- [scripts/data/code_dataset.py](scripts/data/code_dataset.py)

</details>



## Purpose and Scope

This document provides an overview of RLLM's data management infrastructure, which handles the complete pipeline from raw problem datasets to training-ready data structures. The system supports multiple domains (code, math, web) and standardizes diverse data sources into a unified format for reinforcement learning training.

For details on specific preprocessing pipelines and dataset schemas, see [Dataset Preparation](#6.1). For information about dataset type enumerations and configuration classes, see [Dataset Types and Formats](#6.2). For details on how trajectories are assembled and transformed for training, see [Trajectory Processing](#6.3).

## Data Pipeline Architecture

The data management system consists of three main stages: raw data ingestion, standardization to parquet format, and runtime loading with transformation.

```mermaid
graph TB
    subgraph "Stage 1: Raw Data Sources"
        MathSources["Math Sources<br/>AIME, AMC, MATH<br/>GSM8K, OMNI_MATH"]
        CodeSources["Code Sources<br/>TACO, APPS, LeetCode<br/>LiveCodeBench, CodeForces"]
        WebSources["Web Sources<br/>GAIA"]
    end
    
    subgraph "Stage 2: Preprocessing & Standardization"
        PreprocessScript["Preprocessing Scripts<br/>scripts/data/code_dataset.py<br/>scripts/data/math_dataset.py"]
        
        MathSources --> PreprocessScript
        CodeSources --> PreprocessScript
        WebSources --> PreprocessScript
        
        PreprocessScript --> StandardSchema["Standard Schema<br/>data_source, prompt, ability<br/>reward_model, extra_info"]
    end
    
    subgraph "Stage 3: Parquet Storage"
        StandardSchema --> TrainParquet["Training Parquets<br/>train_taco.parquet<br/>train_livecodebench.parquet<br/>deepscaler_code.parquet"]
        StandardSchema --> TestParquet["Test Parquets<br/>test_livecodebench.parquet<br/>test_humanevalplus.parquet"]
    end
    
    subgraph "Stage 4: Runtime Loading"
        TrainParquet --> LoadDataset["load_dataset()<br/>rllm/data/utils.py"]
        TestParquet --> LoadDataset
        
        DatasetConfig["DatasetConfig<br/>datasets, weights<br/>batch_size"]
        
        LoadDataset --> DataLoader["DataLoader<br/>Batch sampling<br/>Weighted mixing"]
        DatasetConfig --> DataLoader
    end
    
    subgraph "Stage 5: Training Integration"
        DataLoader --> TaskInfo["task_info dict<br/>problem, data_source<br/>ground_truth"]
        
        TaskInfo --> AgentEnv["Agent/Environment<br/>Trajectory generation"]
        TaskInfo --> RewardFn["RewardFunction<br/>Evaluation"]
    end
    
    style StandardSchema fill:#f9f9f9
    style DataLoader fill:#f9f9f9
    style TaskInfo fill:#f9f9f9
```

**Sources:** [scripts/data/code_dataset.py](), [rllm/data/utils.py](), [rllm/data/dataset_types.py]()

## Dataset Organization

RLLM organizes datasets into a hierarchical structure based on training vs. testing split and problem domain.

### Directory Structure

```
rllm/data/
├── train/
│   ├── math/
│   │   ├── aime.json
│   │   ├── amc.json
│   │   ├── math.json
│   │   └── gsm8k.json
│   ├── code/
│   │   ├── taco.json
│   │   ├── apps.json
│   │   └── livecodebench.json
│   └── web/
│       └── gaia.json
└── test/
    ├── math/
    ├── code/
    └── web/
```

### Dataset Enumeration System

RLLM uses Python enums to define available datasets, organized by domain and split. The `TrainDataset` and `TestDataset` classes in [rllm/data/dataset_types.py:6-56]() define all supported datasets:

| Domain | Training Datasets | Test Datasets |
|--------|------------------|---------------|
| **Math** | AIME, AMC, MATH, GSM8K, OMNI_MATH, NUMINA_OLYMPIAD | AIME, AMC, MATH, GSM8K, MINERVA, OLYMPIAD_BENCH |
| **Code** | TACO, APPS, CODEFORCES, LIVECODEBENCH, LEETCODE, PRIMEINTELLECT, KODCODE | TACO, CODEFORCES, LIVECODEBENCH, LEETCODE, HUMANEVALPLUS |
| **Web** | GAIA | GAIA |

**Sources:** [rllm/data/dataset_types.py:6-56]()

## Standard Data Schema

All datasets are standardized to a common parquet schema during preprocessing. This enables uniform handling across different data sources and domains.

### Core Schema Fields

```mermaid
graph LR
    subgraph "Standard Record Schema"
        DataSource["data_source<br/>string<br/>e.g. 'taco', 'aime'"]
        Prompt["prompt<br/>list of messages<br/>[{role, content}]"]
        Ability["ability<br/>string<br/>'code' or 'math'"]
        RewardModel["reward_model<br/>dict<br/>{style, ground_truth}"]
        ExtraInfo["extra_info<br/>dict<br/>split, index, reference"]
    end
    
    DataSource --> RecordDict["Complete Record<br/>Dict[str, Any]"]
    Prompt --> RecordDict
    Ability --> RecordDict
    RewardModel --> RecordDict
    ExtraInfo --> RecordDict
    
    RecordDict --> ParquetFile["Parquet File<br/>train_*.parquet<br/>test_*.parquet"]
    
    style RecordDict fill:#f9f9f9
```

**Sources:** [scripts/data/code_dataset.py:55-67]()

### Schema Field Specifications

The preprocessing pipeline in [scripts/data/code_dataset.py:35-67]() creates records with the following structure:

- **`data_source`** (str): Identifier for the original dataset (e.g., "taco", "livecodebench", "aime")
- **`prompt`** (list): List of message dictionaries with `role` and `content` keys, formatted for LLM consumption
- **`ability`** (str): Problem domain ("code" or "math")
- **`reward_model`** (dict): Contains:
  - `style`: Always "rule" (rule-based evaluation)
  - `ground_truth`: JSON-encoded test cases or expected answers
- **`extra_info`** (dict): Metadata including:
  - `split`: "train" or "test"
  - `index`: Position in original dataset
  - `reference`: Optional reference solution
  - `task`: Complete task dictionary for reward computation

**Sources:** [scripts/data/code_dataset.py:55-67]()

## Data Loading Infrastructure

### Dataset Configuration

The `DatasetConfig` class in [rllm/data/dataset_types.py:69-125]() manages dataset selection and mixing during training.

```python
@dataclass
class DatasetConfig:
    datasets: list[Dataset] | list[str] | str
    dataset_weights: list[float]
    dataloader_batch_size: int = 8
```

**Key Features:**
- Accepts dataset names as strings or enum values
- Automatically converts string names to corresponding `TrainDataset` or `TestDataset` enums
- Supports weighted sampling for multi-dataset training
- Validates weights match number of datasets

**Sources:** [rllm/data/dataset_types.py:69-125]()

### Dataset Loading Function

The `load_dataset()` function in [rllm/data/utils.py:11-64]() provides the primary interface for loading preprocessed datasets:

```mermaid
graph TB
    EnumInput["Dataset Enum<br/>TrainDataset.Code.TACO<br/>TestDataset.Math.AIME"]
    
    EnumInput --> ExtractInfo["Extract Metadata<br/>dataset_name = enum.value.lower()<br/>category = enum.__class__.__name__<br/>data_dir = 'train' or 'test'"]
    
    ExtractInfo --> BuildPath["Construct Path<br/>rllm/data/{data_dir}/{category}/{name}.json"]
    
    BuildPath --> LoadJSON["Load JSON File<br/>json.load(f)"]
    
    LoadJSON --> ReturnList["Return List[Dict[str, Any]]<br/>Each dict is one problem"]
    
    style BuildPath fill:#f9f9f9
```

**Usage Example:**
```python
from rllm.data.dataset_types import TrainDataset
from rllm.data.utils import load_dataset

# Load TACO training dataset
taco_data = load_dataset(TrainDataset.Code.TACO)
# Returns: List[Dict] with standardized schema
```

**Sources:** [rllm/data/utils.py:11-64]()

## Reward System Integration

The data management system integrates closely with the reward evaluation infrastructure. Each dataset record contains the information needed for reward computation.

### Task Information Flow

```mermaid
graph LR
    ParquetRecord["Parquet Record<br/>data_source, prompt<br/>reward_model.ground_truth"]
    
    ParquetRecord --> ExtractTask["Extract task_info<br/>from extra_info.task"]
    
    ExtractTask --> TaskInfoDict["task_info dict<br/>{problem, data_source,<br/>problem_type, ground_truth}"]
    
    TaskInfoDict --> RewardInput["RewardInput<br/>task_info + action"]
    
    RewardInput --> DispatchReward{Reward Type<br/>Dispatch}
    
    DispatchReward -->|CODE| RewardCodeFn["RewardCodeFn<br/>rllm/rewards/code_reward.py"]
    DispatchReward -->|MATH| RewardMathFn["RewardMathFn<br/>rllm/rewards/math_reward.py"]
    
    RewardCodeFn --> RewardOutput["RewardOutput<br/>{reward, is_correct, metadata}"]
    RewardMathFn --> RewardOutput
    
    style TaskInfoDict fill:#f9f9f9
    style RewardOutput fill:#f9f9f9
```

**Sources:** [rllm/rewards/code_reward.py:408-471](), [rllm/rewards/math_reward.py:29-94](), [rllm/rewards/reward_types.py]()

### Reward Configuration

The `RewardConfig` class in [rllm/rewards/reward_types.py:10-35]() defines parameters for reward computation:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `correct_reward` | float | 1.0 | Reward for correct answers |
| `incorrect_reward` | float | 0.0 | Reward for incorrect answers |
| `format_error_reward` | float | 0.0 | Reward for format violations |
| `unk_error_reward` | float | 0.0 | Reward for unknown errors |
| `toolcall_bonus` | float | 0.5 | Bonus for using tools correctly |
| `use_together_code_interpreter` | bool | False | Use external code execution service |

**Sources:** [rllm/rewards/reward_types.py:10-35]()

## Domain-Specific Data Handling

### Code Domain

Code datasets require special handling for test case formatting and execution. The preprocessing pipeline in [scripts/data/code_dataset.py]() handles multiple test case formats:

**Test Case Format Variations:**

1. **TACO/APPS Format** (dict with lists):
   ```json
   {
     "inputs": ["1 2\n3 4", "5 6\n7 8"],
     "outputs": ["7", "13"]
   }
   ```

2. **LiveCodeBench/CodeForces Format** (list of dicts):
   ```json
   [
     {"input": "1 2\n3 4", "output": "7"},
     {"input": "5 6\n7 8", "output": "13"}
   ]
   ```

3. **LeetCode Format** (functional tests):
   ```json
   {
     "functional": "assert solution.func(input) == expected"
   }
   ```

The `postprocess_lcb_sample()` function in [rllm/rewards/code_reward.py:151-170]() normalizes these formats. For function-based tests, metadata includes the `func_name` field extracted during preprocessing [scripts/data/code_dataset.py:39-46]().

**Sources:** [scripts/data/code_dataset.py:35-67](), [rllm/rewards/code_reward.py:151-170]()

### Math Domain

Math datasets store ground truth answers in various formats (strings, numbers, lists). The `RewardMathFn` in [rllm/rewards/math_reward.py:29-94]() handles:

- Single answers: `"42"` or `42`
- Multiple valid answers: `["10", "x^4 - 2*x^3 + 24"]`
- LaTeX-formatted answers: `"\\boxed{42}"`

The preprocessing pipeline stores these directly in the `ground_truth` field, and the reward function normalizes them at evaluation time using `extract_answer()` for LaTeX expressions.

**Sources:** [rllm/rewards/math_reward.py:29-94]()

## Data Flow Through Training

The complete data flow from parquet files to model updates follows this sequence:

```mermaid
graph TB
    subgraph "Data Loading"
        Parquet["Parquet Files<br/>train_*.parquet"]
        Parquet --> DataLoader["DataLoader<br/>Weighted sampling<br/>Batch creation"]
    end
    
    subgraph "Episode Generation"
        DataLoader --> BatchTasks["Batch of Tasks<br/>List[task_info]"]
        BatchTasks --> EnvInit["Environment<br/>Initialization"]
        EnvInit --> AgentRollout["Agent Rollout<br/>Generate trajectories"]
    end
    
    subgraph "Reward Computation"
        AgentRollout --> Trajectories["Trajectories<br/>Actions + observations"]
        Trajectories --> RewardEval["RewardFunction<br/>Evaluate actions"]
        BatchTasks --> RewardEval
        RewardEval --> RewardedTrajectories["Trajectories + Rewards"]
    end
    
    subgraph "Training Data"
        RewardedTrajectories --> TrajectoryProcess["Trajectory Processing<br/>Tokenization, masking<br/>See page 6.3"]
        TrajectoryProcess --> DataProto["DataProto<br/>Training-ready tensors"]
        DataProto --> PPOUpdate["PPO Update<br/>Actor/Critic"]
    end
    
    style DataLoader fill:#f9f9f9
    style RewardEval fill:#f9f9f9
    style DataProto fill:#f9f9f9
```

**Key Steps:**

1. **Data Loading**: Parquet files are loaded and batched according to `DatasetConfig` weights
2. **Episode Generation**: Tasks initialize environments, agents generate trajectories (see [Agent Execution Engine](#2.2))
3. **Reward Computation**: `RewardFunction` evaluates agent actions against `ground_truth` from task_info
4. **Training Data**: Trajectories are transformed into `DataProto` objects (see [Trajectory Processing](#6.3))
5. **Model Updates**: PPO algorithm uses DataProto for actor/critic updates (see [Training Backends](#3))

**Sources:** Based on overall system architecture from diagrams and [scripts/data/code_dataset.py](), [rllm/data/utils.py](), [rllm/rewards/code_reward.py](), [rllm/rewards/math_reward.py]()

## LiveCodeBench Special Handling

LiveCodeBench requires special prompt formatting to ensure proper code generation. The `fetch_live_code_bench_system_prompt()` function in [rllm/data/utils.py:66-76]() adds:

- Generic system message from `LCB_SYSTEM_MESSAGE_GENERIC`
- Format instructions (`LCB_FORMATTING_MESSAGE_WITH_STARTER_CODE` or `LCB_FORMATTING_WITHOUT_STARTER_CODE`)
- Starter code template when provided
- Code block delimiters for output parsing

This preprocessing happens during dataset preparation [scripts/data/code_dataset.py:50-52]() and ensures the model generates code in the expected format.

**Sources:** [rllm/data/utils.py:66-76](), [scripts/data/code_dataset.py:50-52]()

---

