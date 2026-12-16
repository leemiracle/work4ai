<!-- source: DeepWiki mcp.deepwiki.com · repo verl-project/verl-recipe · extra page Data Preparation Pipeline · fetched 2026-11-22 -->

# Data Preparation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [spo/README.md](spo/README.md)
- [spo/agent_loop/__init__.py](spo/agent_loop/__init__.py)
- [spo/agent_loop/spo_agent_loop.py](spo/agent_loop/spo_agent_loop.py)
- [spo/agent_loop/spo_tool_agent_loop.py](spo/agent_loop/spo_tool_agent_loop.py)
- [spo/config/spo_agent.yaml](spo/config/spo_agent.yaml)
- [spo/config/spo_trainer.yaml](spo/config/spo_trainer.yaml)
- [spo/environment.yml](spo/environment.yml)
- [spo/estimate_offline_values/eval.sh](spo/estimate_offline_values/eval.sh)
- [spo/estimate_offline_values/merge_offline_values.py](spo/estimate_offline_values/merge_offline_values.py)
- [spo/estimate_offline_values/split_dapo_into_subsets.py](spo/estimate_offline_values/split_dapo_into_subsets.py)

</details>



This document details the three-phase data preparation pipeline used in the SPO recipe to preprocess training data and generate offline value estimates. The pipeline consists of dataset splitting, offline value estimation using a pretrained model, and merging of results. For information about the SPO algorithm itself, see [Algorithm Overview](#7.2.1). For training configuration details, see [Training Configuration](#7.2.3).

The pipeline is required before SPO training and generates a JSON file mapping prompts to their estimated value scores, which enables Thompson Sampling-based prompt selection during training.

## Pipeline Overview

The SPO data preparation pipeline transforms a raw training dataset into offline value estimates through three sequential phases:

```mermaid
graph LR
    RawDataset["Raw Training Dataset<br/>(HuggingFace or local)"]
    
    Phase1["Phase 1: Split<br/>split_dapo_into_subsets.py"]
    Subsets["Subset Parquet Files<br/>subset_0.parquet<br/>subset_1.parquet<br/>..."]
    
    Phase2["Phase 2: Estimate Values<br/>eval.sh"]
    SubsetResults["Subset Results<br/>validation_data/0.jsonl<br/>per subset"]
    
    Phase3["Phase 3: Merge<br/>merge_offline_values.py"]
    FinalOutput["offline_values.json<br/>{prompt: [scores]}"]
    
    Training["SPO Training<br/>Thompson Sampling"]
    
    RawDataset --> Phase1
    Phase1 --> Subsets
    Subsets --> Phase2
    Phase2 --> SubsetResults
    SubsetResults --> Phase3
    Phase3 --> FinalOutput
    FinalOutput --> Training
```

**Sources:** [spo/README.md:68-181]()

## Phase 1: Dataset Splitting

The first phase splits the training dataset into manageable subsets to enable parallel processing in Phase 2. This is handled by the `split_dapo_into_subsets.py` script.

### Script Interface

| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| `--dataset` | string | No | `open-r1/DAPO-Math-17k-Processed` | HuggingFace dataset ID or local path |
| `--output_dir` | string | Yes | - | Directory for output parquet files |
| `--num_subsets` | int | No | 5 | Number of subsets to create |

**Sources:** [spo/estimate_offline_values/split_dapo_into_subsets.py:21-29]()

### Execution

```bash
python recipe/spo/estimate_offline_values/split_dapo_into_subsets.py \
    --dataset open-r1/DAPO-Math-17k-Processed \
    --output_dir DAPO-Math-17k-Processed_Splits \
    --num_subsets 5
```

### Implementation Detail

The script uses `datasets.load_dataset` to fetch the data and `dataset.shard` to partition the data into the requested number of subsets before saving them as Parquet files. [spo/estimate_offline_values/split_dapo_into_subsets.py:43-52]()

### Output Structure

The script generates multiple parquet files in the specified output directory:

```
DAPO-Math-17k-Processed_Splits/
├── subset_0.parquet
├── subset_1.parquet
├── subset_2.parquet
├── subset_3.parquet
└── subset_4.parquet
```

**Sources:** [spo/README.md:88-93]()

## Phase 2: Offline Value Estimation

The second phase generates offline value estimates for each subset using a pretrained model. This phase can be parallelized by processing multiple subsets concurrently.

### Script Execution Flow

```mermaid
graph TB
    EnvVars["Environment Variables<br/>OUTPUT_DIR, DATA_FILE<br/>MODEL_PATH, EXP_NAME"]
    
    EvalScript["eval.sh<br/>Shell wrapper"]
    
    MainPPO["recipe.spo.spo_main_ppo<br/>(called by eval.sh)"]
    
    DatasetCls["CustomRLHFDataset<br/>recipe/spo/spo_retool.py"]
    RewardFn["compute_score<br/>recipe/spo/spo_retool.py"]
    
    LoadModel["Load Pretrained Model<br/>actor_rollout_ref.model.path"]
    
    GenerateResponses["Generate Responses<br/>vLLM Async Rollout"]
    ComputeRewards["Compute Rewards<br/>custom_reward_function"]
    
    SaveResults["Save Results<br/>validation_data/0.jsonl"]
    
    EnvVars --> EvalScript
    EvalScript --> MainPPO
    MainPPO --> DatasetCls
    MainPPO --> RewardFn
    MainPPO --> LoadModel
    LoadModel --> GenerateResponses
    GenerateResponses --> ComputeRewards
    ComputeRewards --> SaveResults
```

**Sources:** [spo/estimate_offline_values/eval.sh:64-124]()

### Batch Processing

Process each subset individually by overriding environment variables:

```bash
OUTPUT_DIR=spo_verl_pr \
DATA_FILE=DAPO-Math-17k-Processed_Splits/subset_0.parquet \
MODEL_PATH=Qwen/Qwen3-8B \
EXP_NAME=offline_value_estimation_subset_0 \
sh recipe/spo/estimate_offline_values/eval.sh
```

### Environment Variables in `eval.sh`

| Variable | Description | Default |
|----------|-------------|---------|
| `OUTPUT_DIR` | Root directory for all outputs | `.` |
| `DATA_FILE` | Path to subset parquet file | `""` |
| `MODEL_PATH` | HuggingFace model ID or path | `""` |
| `EXP_NAME` | Unique experiment identifier | `offline_value_estimation` |
| `N_VAL` | Number of responses per prompt for validation | `8` |

**Sources:** [spo/estimate_offline_values/eval.sh:8-13]()

### Output Directory Structure

Results are saved in the `trainer.validation_data_dir` directory. The structure is determined by the `EXP_NAME` passed to the script:

```
offline_value_estimation/
├── offline_value_estimation_subset_0/
│   └── validation_data/
│       └── 0.jsonl
├── offline_value_estimation_subset_1/
│   └── validation_data/
│       └── 0.jsonl
...
```

**Sources:** [spo/README.md:131-150]()

## Phase 3: Merging Offline Value Estimates

The final phase merges all subset results into a single JSON file that maps prompts to their corresponding value score arrays.

### Data Flow Diagram

```mermaid
graph TB
    InputFiles["*.jsonl subset files"]
    
    Discover["Discover All Subset Files<br/>glob.glob(pattern)"]
    
    ConcurrentLoad["Concurrent Loading<br/>ThreadPoolExecutor"]
    
    ParseJSONL["load_and_parse<br/>json.loads per line"]
    
    Merge["Merge by Prompt<br/>Group item['score'] by item['input']"]
    
    Subsample["Subsample Scores<br/>random.sample(scores, max)"]
    
    Output["offline_values.json<br/>{prompt: [scores]}"]
    
    InputFiles --> Discover
    Discover --> ConcurrentLoad
    ConcurrentLoad --> ParseJSONL
    ParseJSONL --> Merge
    Merge --> Subsample
    Subsample --> Output
```

**Sources:** [spo/estimate_offline_values/merge_offline_values.py:44-117]()

### Script Interface

The `merge_offline_values.py` script accepts the following parameters:

| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| `--input_dir` | string | Yes | - | Directory containing subset outputs |
| `--output_file` | string | Yes | - | Path for merged JSON output |
| `--pattern` | string | No | `offline_value_estimation_subset_*/validation_data/0.jsonl` | Glob pattern for subset files |
| `--max_scores_per_prompt` | int | No | 8 | Max scores to keep per prompt |

**Sources:** [spo/estimate_offline_values/merge_offline_values.py:141-161]()

### Output Format

The merged `offline_values.json` file contains a dictionary mapping prompts to their offline value score arrays:

```json
{
  "prompt_1": [score_1, score_2, score_3, ...],
  "prompt_2": [score_1, score_2, ...],
  "prompt_N": [score_1, score_2, score_3, score_4, ...]
}
```

The script extracts the prompt by splitting the `input` field in the JSONL: `item["input"].split("user\n")[-1].split("\nassistant")[0].strip()`. [spo/estimate_offline_values/merge_offline_values.py:89]()

## File Path Reference

| Component | File Path | Description |
|-----------|-----------|-------------|
| Dataset Splitting | `recipe/spo/estimate_offline_values/split_dapo_into_subsets.py` | Logic for sharding HF datasets |
| Value Estimation | `recipe/spo/estimate_offline_values/eval.sh` | Orchestration script for running PPO in `val_only` mode |
| Result Merging | `recipe/spo/estimate_offline_values/merge_offline_values.py` | Multi-threaded parser and aggregator for value scores |
| SPO Main Entry | `recipe/spo/spo_main_ppo.py` | Modified PPO entry point used for both estimation and training |

**Sources:** [spo/README.md:1-207]()

## Pipeline Configuration

### Parallelization Strategy

Phase 2 (offline value estimation) is computationally expensive as it requires model inference and reward calculation. The `eval.sh` script configures vLLM with `actor_rollout_ref.rollout.tensor_model_parallel_size` (default 4) and training with `actor_rollout_ref.actor.ulysses_sequence_parallel_size` (default 8). [spo/estimate_offline_values/eval.sh:56-57]()

### Score Sampling

The `--max_scores_per_prompt` parameter in Phase 3 controls the number of scores kept per prompt. This corresponds to the `trainer.spo.offline_N` parameter in the SPO trainer configuration. [spo/config/spo_trainer.yaml:16]()

**Sources:** [spo/estimate_offline_values/merge_offline_values.py:98-104](), [spo/config/spo_trainer.yaml:13-16]()

---

