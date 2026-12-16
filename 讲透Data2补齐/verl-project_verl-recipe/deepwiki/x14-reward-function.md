<!-- source: DeepWiki mcp.deepwiki.com · repo verl-project/verl-recipe · extra page Reward Function · fetched 2026-11-22 -->

# Reward Function

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [char_count/README.md](char_count/README.md)
- [char_count/create_dataset.py](char_count/create_dataset.py)
- [char_count/reward_function.py](char_count/reward_function.py)
- [char_count/train_grpo.sh](char_count/train_grpo.sh)
- [char_count/train_sft.sh](char_count/train_sft.sh)

</details>



This page documents the custom reward function implementation for the `char_count` tutorial recipe. The reward function evaluates generated responses by extracting boxed answers and comparing them against ground truth values, providing binary feedback (0 or 1) for reinforcement learning.

For information about the overall GRPO training process that uses this reward function, see [GRPO Training](#7.1.4). For details on how ground truth values are generated and stored in the dataset, see [Dataset Generation](#7.1.2). For general information about implementing custom reward functions in other recipes, see [Custom Reward Functions](#9.1).

## Reward Function Interface

All custom reward functions in `verl-recipe` must implement a standardized interface with four parameters:

```python
def char_count_reward_function(data_source, solution_str, ground_truth, extra_info=None):
    # Implementation
```

**Parameter Definitions:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `data_source` | `str` | Dataset identifier (e.g., "char_count") from the parquet file's `data_source` column |
| `solution_str` | `str` | The model's generated response text, produced during rollout |
| `ground_truth` | Varies | The correct answer, extracted from the dataset's `reward_model.ground_truth` field |
| `extra_info` | `dict` or `None` | Optional additional context from the dataset's `extra_info` column |

**Return Value:**
- `float`: Reward score. For `char_count`, this is binary: `1` for correct answers, `0` for incorrect answers.

Sources: [char_count/reward_function.py:22-34]()

---

## Implementation Architecture

The reward function implementation consists of three main components: answer extraction, validation, and comparison logic.

### Answer Extraction Pipeline

```mermaid
graph LR
    ModelOutput["Model Generated Text<br/>(solution_str)"]
    ExtractBoxed["math_reward.last_boxed_only_string()<br/>Extract \\boxed{...} content"]
    RemoveBoxed["math_reward.remove_boxed()<br/>Strip formatting"]
    Compare["String Comparison<br/>with ground_truth"]
    Reward["Binary Reward<br/>0 or 1"]
    
    ModelOutput --> ExtractBoxed
    ExtractBoxed -->|None if no box| Reward
    ExtractBoxed -->|Found boxed string| RemoveBoxed
    RemoveBoxed --> Compare
    Compare -->|Match| Reward
    Compare -->|Mismatch| Reward
```

**Diagram: Answer Extraction and Reward Computation Flow**

Sources: [char_count/reward_function.py:22-34](), [char_count/create_dataset.py:152-152]()

---

### Core Implementation Logic

The reward function uses utility functions from the `verl` framework's math reward module:

**Step 1: Extract Boxed Answer**

[char_count/reward_function.py:24]() calls `math_reward.last_boxed_only_string(solution_str)` to locate the final `\boxed{...}` expression in the generated text. This handles Chain of Thought responses where the model may output intermediate reasoning steps before the final answer.

Example input:
```
n = n
i != n
n = n
e != n
\boxed{2}
```

The function extracts: `\boxed{2}`

**Step 2: Remove Box Formatting**

[char_count/reward_function.py:27]() calls `math_reward.remove_boxed(last_boxed_string)` to strip the LaTeX boxing and extract the raw answer string.

From `\boxed{2}` → `2`

**Step 3: String Comparison**

[char_count/reward_function.py:28-31]() performs exact string matching between the extracted answer and `ground_truth`:

```python
if solution == ground_truth:
    return 1
else:
    return 0
```

Sources: [char_count/reward_function.py:22-34]()

---

### Error Handling

The reward function implements defensive error handling to ensure robustness:

```mermaid
graph TB
    Start["char_count_reward_function()"]
    TryBlock["try: Execute extraction logic"]
    CheckNone["last_boxed_string is None?"]
    ReturnZero1["return 0"]
    RemoveBox["math_reward.remove_boxed()"]
    Compare["solution == ground_truth"]
    ReturnOne["return 1"]
    ReturnZero2["return 0"]
    Except["except Exception"]
    Print["print(ground_truth, solution_str)"]
    ReturnZero3["return 0"]
    
    Start --> TryBlock
    TryBlock --> CheckNone
    CheckNone -->|Yes| ReturnZero1
    CheckNone -->|No| RemoveBox
    RemoveBox --> Compare
    Compare -->|True| ReturnOne
    Compare -->|False| ReturnZero2
    TryBlock -->|Exception raised| Except
    Except --> Print
    Print --> ReturnZero3
```

**Diagram: Error Handling Flow**

**Failure Modes:**

1. **Missing Boxed Answer** ([char_count/reward_function.py:25-26]()): If `last_boxed_only_string()` returns `None` (no `\boxed{}` found), returns `0`.

2. **Parsing Exceptions** ([char_count/reward_function.py:32-34]()): Any exception during extraction is caught, the problematic input is printed for debugging, and `0` is returned.

3. **Incorrect Answers**: Normal case of wrong answers returns `0` ([char_count/reward_function.py:30-31]()).

This conservative error handling ensures that malformed or incomplete responses receive zero reward rather than causing training crashes.

Sources: [char_count/reward_function.py:22-34]()

---

## Configuration and Usage

### Training Script Configuration

The reward function is specified in the training configuration using Hydra parameters:

```bash
custom_reward_function.path=./reward_function.py
custom_reward_function.name=char_count_reward_function
```

[char_count/train_grpo.sh:44-45]() shows the configuration in the GRPO training script.

**Configuration Parameters:**

| Parameter | Value | Description |
|-----------|-------|-------------|
| `custom_reward_function.path` | `./reward_function.py` | Relative or absolute path to the Python file containing the reward function |
| `custom_reward_function.name` | `char_count_reward_function` | Function name to import and call |

Sources: [char_count/train_grpo.sh:44-45]()

---

### Dataset Structure Requirements

The reward function expects specific fields in the parquet dataset:

```mermaid
graph LR
    Dataset["RL Dataset Parquet"]
    PromptCol["prompt column<br/>List of message dicts"]
    DataSourceCol["data_source column<br/>'char_count'"]
    RewardModelCol["reward_model column<br/>Dict with ground_truth"]
    ExtraInfoCol["extra_info column<br/>Optional metadata"]
    
    Dataset --> PromptCol
    Dataset --> DataSourceCol
    Dataset --> RewardModelCol
    Dataset --> ExtraInfoCol
    
    RewardModelCol --> GroundTruth["ground_truth field<br/>e.g., '2'"]
    ExtraInfoCol --> Response["response field<br/>Reference CoT solution"]
```

**Diagram: Dataset Structure for Reward Computation**

The dataset structure is created by `create_dataset.py`. Key fields:

- **`prompt`**: List of message dictionaries in chat format ([char_count/create_dataset.py:157-163]())
- **`data_source`**: Always set to `"char_count"` ([char_count/create_dataset.py:165]())
- **`reward_model`**: Dictionary containing:
  - `style`: `"rule"` (indicates rule-based reward)
  - `ground_truth`: The correct answer extracted from the reference solution using `remove_boxed(last_boxed_only_string(response))` ([char_count/create_dataset.py:168]())
- **`extra_info`**: Contains the reference response for debugging ([char_count/create_dataset.py:170]())

Sources: [char_count/create_dataset.py:148-198]()

---

## Integration with Training Pipeline

### Reward Computation in PPO/GRPO

The custom reward function is invoked during the rollout phase of training:

```mermaid
sequenceDiagram
    participant Trainer as verl.trainer.main_ppo
    participant Rollout as vLLM Rollout
    participant RewardFn as char_count_reward_function
    participant Dataset as Parquet Dataset
    
    Trainer->>Dataset: Load batch of prompts
    Dataset-->>Trainer: prompts + ground_truth
    Trainer->>Rollout: generate_sequences(prompts)
    Note over Rollout: Generate n=8 responses<br/>per prompt
    Rollout-->>Trainer: Generated responses
    
    loop For each response
        Trainer->>RewardFn: Call with (data_source,<br/>solution_str, ground_truth)
        RewardFn->>RewardFn: Extract boxed answer
        RewardFn->>RewardFn: Compare with ground_truth
        RewardFn-->>Trainer: reward (0 or 1)
    end
    
    Trainer->>Trainer: Compute advantages<br/>using rewards
    Trainer->>Trainer: Update actor policy<br/>with GRPO
```

**Diagram: Reward Function in Training Loop**

**Key Integration Points:**

1. **Rollout Configuration** ([char_count/train_grpo.sh:26-30]()): vLLM is configured to generate `n=8` responses per prompt, providing multiple samples for GRPO advantage estimation.

2. **Advantage Estimator** ([char_count/train_grpo.sh:5]()): With `algorithm.adv_estimator=grpo`, the trainer uses Group Relative Policy Optimization, which requires comparing rewards across the 8 generated responses.

3. **KL Divergence** ([char_count/train_grpo.sh:32]()): The configuration disables KL divergence in the reward with `algorithm.use_kl_in_reward=False`, meaning the reward is purely based on task performance.

4. **Reward Processing**: The binary rewards (0 or 1) from `char_count_reward_function` are used directly in the advantage computation without additional scaling or normalization.

Sources: [char_count/train_grpo.sh:4-32](), [char_count/reward_function.py:22-34]()

---

## Binary Reward Design

The `char_count` task uses a simple binary reward scheme optimized for verifiable mathematical tasks:

**Reward Values:**

| Condition | Reward | Description |
|-----------|--------|-------------|
| Correct answer extracted and matches ground truth | `1` | Model successfully solved the problem |
| Wrong answer extracted | `0` | Model produced incorrect result |
| No boxed answer found | `0` | Model failed to format answer properly |
| Extraction error or exception | `0` | Malformed or unparseable response |

**Design Rationale:**

1. **Sparse Rewards**: The binary scheme provides clear learning signals—either the model succeeds or fails, with no partial credit. This is appropriate for the `char_count` task because the task has a single correct answer and the task is verifiable and deterministic ([char_count/README.md:26-28]()).

2. **Formatting Requirements**: By requiring `\boxed{}` formatting, the reward function encourages the model to provide explicit final answers and maintain the CoT format learned during SFT ([char_count/README.md:11-25]()).

Sources: [char_count/reward_function.py:22-34](), [char_count/README.md:1-64]()

---

## Extension Points

The `char_count` reward function serves as a template for implementing custom reward functions in other tasks:

**Reusable Patterns:**

1. **Mathematical Answer Extraction**: The `math_reward.last_boxed_only_string()` and `math_reward.remove_boxed()` utilities ([char_count/reward_function.py:24-27]()) can be used for any math-based task that requires extracting boxed answers.

2. **Error-Tolerant Design**: The try-except wrapper with zero-reward fallback ([char_count/reward_function.py:32-34]()) ensures training robustness.

3. **Ground Truth Comparison**: The simple string comparison logic ([char_count/reward_function.py:28-31]()) can be adapted for other verification-based tasks.

**Customization for Other Tasks:**

To adapt this reward function for different tasks:

1. **Replace Answer Extraction**: Modify [char_count/reward_function.py:24-27]() to extract answers in your task's format (e.g., JSON parsing, regex matching).

2. **Change Comparison Logic**: Update [char_count/reward_function.py:28-31]() for task-specific validation (e.g., numerical tolerance, set membership, fuzzy matching).

3. **Add Reward Shaping**: Extend beyond binary rewards by incorporating partial credit, length penalties, or style preferences.

Sources: [char_count/reward_function.py:22-34]()

---

