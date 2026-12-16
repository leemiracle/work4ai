<!-- source: DeepWiki mcp.deepwiki.com · repo verl-project/verl-recipe · extra page Dataset Generation · fetched 2026-11-22 -->

# Dataset Generation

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



This page documents the dataset generation process for the `char_count` tutorial recipe. The `create_dataset.py` script generates synthetic training data in two formats: SFT (Supervised Fine-Tuning) format with conversational messages, and RL (Reinforcement Learning) format with structured prompt/reward fields. For the overall task description and problem formulation, see [7.1.1 Task Overview and Dataset]().

## Script Overview

The dataset generation script is located at [char_count/create_dataset.py:1-198]() and can be executed with:

```bash
python3 create_dataset.py \
    --total_number 10000 \
    --min_length 5 \
    --max_length 20 \
    --data_path ~/data/char_count
```

The script generates random word-character pairs with corresponding Chain-of-Thought (CoT) solutions, then splits them into train (90%) and test (10%) sets. It outputs four parquet files:
- `~/data/char_count/sft/train.parquet` - SFT training set
- `~/data/char_count/sft/test.parquet` - SFT test set
- `~/data/char_count/rl/train.parquet` - RL training set
- `~/data/char_count/rl/test.parquet` - RL test set

**Sources:** [char_count/create_dataset.py:86-198](), [char_count/README.md:32-41]()

## Prompt and Response Generation

### Random Sample Generation

The core generation logic is implemented in the `create_prompt_response()` function [char_count/create_dataset.py:34-83](). The function produces examples by sampling from uniform distributions for word length and target character counts.

**Natural Language Space to Code Entity Space: Generation Pipeline**

```mermaid
graph TB
    Start["create_prompt_response(min_length, max_length)"]
    RandLen["Generate random word_length<br/>random.randint(min_length, max_length)"]
    RandCount["Generate random target_count_number<br/>random.randint(1, word_length)"]
    PickChar["Pick random target_char<br/>generate_random_char()"]
    
    AddTarget["Add target_char to char_lst<br/>target_count_number times"]
    AddOthers["Add random chars != target_char<br/>(word_length - target_count_number) times"]
    Shuffle["random.shuffle(char_lst)"]
    Join["'-'.join(char_lst)"]
    
    BuildPrompt["Build prompt using prompt_template"]
    BuildCoT["Build Chain-of-Thought list"]
    BoxAnswer["Append \boxed{number} conclusion"]
    
    Return["Return (prompt, final_answer)"]
    
    Start --> RandLen
    RandLen --> RandCount
    RandCount --> PickChar
    PickChar --> AddTarget
    AddTarget --> AddOthers
    AddOthers --> Shuffle
    Shuffle --> Join
    Join --> BuildPrompt
    BuildPrompt --> BuildCoT
    BuildCoT --> BoxAnswer
    BoxAnswer --> Return
```

The algorithm ensures uniform distribution of both word lengths and answer counts by first determining the target count, then constructing a word that contains exactly that many occurrences [char_count/create_dataset.py:36-43]().

**Sources:** [char_count/create_dataset.py:30-83]()

### Chain-of-Thought Format

Each response follows a structured CoT format that lists each character and its comparison to the target [char_count/create_dataset.py:64-79]():

```text
n = n.
i != n.
n = n.
e != n.
\boxed{2} n in n-i-n-e.
```

The CoT construction logic [char_count/create_dataset.py:64-81]():
1. Iterates through each character in `char_lst`.
2. Compares to `target_char` using `!=` or `=`.
3. Increments a `number` counter for matches.
4. Appends a `\boxed{}` conclusion containing the final count and the full word.

This intermediate reasoning format helps the model learn the counting process rather than just memorizing answers.

**Sources:** [char_count/create_dataset.py:64-83](), [char_count/README.md:11-25]()

## Dataset Formats

### SFT Format

The SFT dataset uses a conversational message format compatible with the verl SFT trainer [char_count/create_dataset.py:116-133]().

**Natural Language Space to Code Entity Space: SFT Schema**

```mermaid
graph LR
    subgraph "SFT Parquet Schema"
        Root["pd.DataFrame(data=sft_train_dataset)"]
        Messages["'messages' column"]
        MsgList["List of message dicts"]
        User["{'role': 'user', 'content': o[0]}"]
        Assistant["{'role': 'assistant', 'content': o[1]}"]
        
        Root --> Messages
        Messages --> MsgList
        MsgList --> User
        MsgList --> Assistant
    end
```

Each row contains a `messages` field with two entries:
- **User message**: The prompt ("How many X are there in word Y?").
- **Assistant message**: The full CoT response with the boxed answer.

This format is used by `verl.trainer.sft_trainer` as configured in [char_count/train_sft.sh:75-84]().

**Sources:** [char_count/create_dataset.py:116-145](), [char_count/train_sft.sh:6-7](), [char_count/train_sft.sh:75-84]()

### RL Format

The RL dataset contains structured fields required by the PPO/GRPO trainer [char_count/create_dataset.py:147-198]().

| Field | Type | Purpose | Example Value |
|-------|------|---------|---------------|
| `prompt` | List[Dict] | User message in conversational format | `[{"role": "user", "content": "How many n..."}]` |
| `data_source` | String | Dataset identifier for reward routing | `"char_count"` |
| `ability` | String | Task category | `"other"` |
| `reward_model` | Dict | Reward computation metadata | `{"style": "rule", "ground_truth": "2"}` |
| `extra_info` | Dict | Additional metadata for debugging | `{"response": "n = n\ni != n\n..."}` |

The `reward_model` field specifies a rule-based reward with the ground truth extracted from the boxed answer [char_count/create_dataset.py:167-169](). The extraction utilizes `last_boxed_only_string` and `remove_boxed` from `verl.utils.reward_score.math_reward` [char_count/create_dataset.py:152-169]().

This ground truth is later used by `char_count_reward_function` [char_count/reward_function.py:22-31]() to verify correctness during RL training.

**Sources:** [char_count/create_dataset.py:147-198](), [char_count/reward_function.py:22-31](), [char_count/train_grpo.sh:6-7]()

## Data Flow and Usage

The generated datasets are consumed by two training stages:

1.  **SFT Stage**: [char_count/train_sft.sh:6-8]() reads from the `sft/` directory, training the model to produce CoT responses.
2.  **RL Stage**: [char_count/train_grpo.sh:6-7]() reads from the `rl/` directory, optimizing for reward using the GRPO algorithm [char_count/train_grpo.sh:4-5]().

The same train/test split (90/10) is maintained across both formats to ensure consistency between SFT and RL evaluation [char_count/create_dataset.py:111-114]().

**Sources:** [char_count/create_dataset.py:103-198](), [char_count/train_sft.sh:6-8](), [char_count/train_grpo.sh:4-7]()

## Implementation Details

### Character and Word Generation

The word construction ensures diversity and correctness:
1.  **Target character selection**: `generate_random_char()` returns `chr(97 + random.randint(0, 25))` for uniform sampling from 'a' to 'z' [char_count/create_dataset.py:30-31]().
2.  **Filler generation**: Adds remaining characters, explicitly checking `char != target_char` to avoid accidental duplicates [char_count/create_dataset.py:49-54]().
3.  **Dash separation**: `"-".join(char_lst)` creates consistent tokenization, making it easier for the model to distinguish individual characters [char_count/create_dataset.py:59](), [char_count/README.md:24-25]().

### File Output and Directory Structure

The script creates directories and writes parquet files using pandas [char_count/create_dataset.py:136-198](). The resulting directory structure is:
```text
~/data/char_count/
├── sft/
│   ├── train.parquet
│   └── test.parquet
└── rl/
    ├── train.parquet
    └── test.parquet
```
The `.parquet` extension is included in `.gitignore` [.gitignore:125]() to prevent accidental commits of large data files.

**Sources:** [char_count/create_dataset.py:136-198](), [.gitignore:125]()

## Command-Line Arguments

The script accepts four command-line arguments [char_count/create_dataset.py:89-93]():

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--total_number` | int | 10000 | Total number of examples to generate |
| `--min_length` | int | 5 | Minimum word length (in characters) |
| `--max_length` | int | 20 | Maximum word length (in characters) |
| `--data_path` | str | `~/data/char_count` | Output directory for parquet files |

The `data_path` is expanded using `os.path.expanduser()` [char_count/create_dataset.py:101]() to handle the `~` home directory notation.

**Sources:** [char_count/create_dataset.py:86-101]()

---

