<!-- source: DeepWiki mcp.deepwiki.com · repo verl-project/verl-recipe · extra page Task Overview and Dataset · fetched 2026-11-22 -->

# Task Overview and Dataset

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



## Purpose and Scope

This page introduces the character counting task used in the `char_count` recipe, explains the Chain-of-Thought (CoT) dataset format, and documents the dataset structure. This recipe serves as a beginner-friendly tutorial for Reinforcement Learning with Verifiable Rewards (RLVR) using the `verl` framework. For information about training with this dataset, see [Supervised Fine-Tuning](#7.1.3) and [GRPO Training](#7.1.4). For details about the reward function that evaluates model outputs, see [Reward Function](#7.1.5).

## Character Counting Task

The `char_count` recipe implements a simple NLP task designed for beginners to understand RLVR. The task asks a language model to count the occurrences of a specific character within a word.

**Task Definition**: Given a target character and a word, count how many times the character appears in the word.

**Prompt Format**: `"How many {char} are there in word {word}?"` [char_count/create_dataset.py:27]()

The task has several characteristics that make it ideal for learning:
- **Verifiable**: The answer can be programmatically checked using rule-based logic [char_count/reward_function.py:22-34]().
- **Minimal compute**: Can be trained on a consumer GPU with 8GB memory using small models like `SmolLM2-135M` [char_count/README.md:7-9]().
- **Controllable difficulty**: Word length and answer distribution can be configured via command-line arguments [char_count/create_dataset.py:89-93]().
- **Interpretable**: The reasoning process is transparent and easy to validate via CoT steps.

**Sources**: [char_count/README.md:1-28](), [char_count/create_dataset.py:16-27]()

### Design Decisions

The task implementation includes specific design choices to facilitate learning:

| Aspect | Implementation | Rationale |
|--------|---------------|-----------|
| Character separator | Dashes between chars (`n-i-n-e`) | Ensures consistent tokenization—each character typically becomes a single token [char_count/README.md:24-25](). |
| Word generation | Random sampling from `a-z` | Creates uniform distribution, not limited to dictionary words [char_count/create_dataset.py:30-31](). |
| Answer distribution | Uniform within configurable range | Prevents bias toward specific counts [char_count/create_dataset.py:37-38](). |
| Output format | `\boxed{answer}` | Standard format for verifiable rewards in math-like tasks [char_count/README.md:13-21](). |

**Sources**: [char_count/README.md:19-28](), [char_count/create_dataset.py:30-60]()

## Chain-of-Thought Format

The dataset uses a Chain-of-Thought (CoT) format that teaches the model to solve the problem step-by-step. Each step compares one character from the word against the target character.

### CoT Structure

```text
Question: How many n are there in word n-i-n-e?
Answer:
n = n
i != n
n = n
e != n
\boxed{2} n in n-i-n-e.
```

**CoT Components**:
1. **Character comparison steps**: Each character is compared using `=` (match) or `!=` (no match) [char_count/create_dataset.py:66-75]().
2. **Final answer**: Wrapped in `\boxed{count}` format, followed by a summary statement [char_count/create_dataset.py:77-79]().

**Sources**: [char_count/README.md:10-21](), [char_count/create_dataset.py:64-83]()

### CoT Generation Flow

```mermaid
graph TB
    subgraph "create_prompt_response [char_count/create_dataset.py:34-83]"
        A["generate_random_char()"] --> B["Generate target_char"]
        B --> C["Create target_count_number<br/>(random.randint)"]
        C --> D["Build char_lst:<br/>Add target_char × target_count_number"]
        D --> E["Add random non-target chars"]
        E --> F["random.shuffle(char_lst)"]
        F --> G["word = '-'.join(char_lst)"]
        
        G --> H["prompt_template.format()"]
        
        G --> I["Generate CoT steps"]
        I --> J["For each char:<br/>char != target_char OR<br/>char = target_char"]
        J --> K["conclusion = '\\boxed{number}'"]
        K --> L["final_answer = '\\n'.join(steps)"]
        
        H --> M["Return (prompt, final_answer)"]
        L --> M
    end
```

**Sources**: [char_count/create_dataset.py:34-83]()

## Dataset Structure

The generation process creates two formats: one for Supervised Fine-Tuning (SFT) and one for Reinforcement Learning (RL).

### SFT Dataset Format

The SFT dataset uses a message-based format compatible with `verl.trainer.sft_trainer` [char_count/train_sft.sh:4]():

```python
{
    "messages": [
        [
            {"role": "user", "content": "How many n are there in word n-i-n-e?"},
            {"role": "assistant", "content": "n = n\ni != n\nn = n\ne != n\n\\boxed{2} n in n-i-n-e."}
        ]
    ]
}
```

**Sources**: [char_count/create_dataset.py:116-133]()

### RL Dataset Format

The RL dataset includes metadata required by `verl.trainer.main_ppo` [char_count/train_grpo.sh:4]():

```python
{
    "prompt": [[{"role": "user", "content": "..."}]],
    "data_source": ["char_count"],
    "ability": ["other"],
    "reward_model": [{"style": "rule", "ground_truth": "2"}],
    "extra_info": [{"response": "n = n\ni != n\n..."}]
}
```

**RL Dataset Fields**:

| Field | Purpose |
|-------|---------|
| `prompt` | User message in chat format for rollouts [char_count/create_dataset.py:164](). |
| `data_source` | Dataset identifier used by reward managers [char_count/create_dataset.py:165](). |
| `reward_model` | Contains `ground_truth` extracted via `remove_boxed` [char_count/create_dataset.py:167-169](). |
| `extra_info` | Stores the original CoT response for reference [char_count/create_dataset.py:170](). |

**Sources**: [char_count/create_dataset.py:148-188]()

### Dataset Processing and Output

```mermaid
graph TB
    subgraph "Dataset Generation [char_count/create_dataset.py:86-198]"
        A["Generate full_output list"] --> B["random.shuffle()"]
        B --> C["Split 90% train / 10% test"]
        
        C --> D1["Build SFT DataFrame"]
        C --> D2["Build RL DataFrame"]
        
        D1 --> E1["messages key"]
        E1 --> F1["to_parquet('sft/train.parquet')"]
        
        D2 --> E2["prompt, reward_model keys"]
        E2 --> F2["to_parquet('rl/train.parquet')"]
    end
    
    subgraph "Training Scripts [char_count/]"
        F1 --> G1["train_sft.sh<br/>data.train_files"]
        F2 --> G2["train_grpo.sh<br/>data.train_files"]
    end
```

**Sources**: [char_count/create_dataset.py:103-198](), [char_count/train_sft.sh:6](), [char_count/train_grpo.sh:6]()

## Generating Training Data

### Running the Dataset Generator

The dataset is created using the `create_dataset.py` script [char_count/README.md:37-40]():

```bash
python3 create_dataset.py \
    --total_number 10000 \
    --min_length 5 \
    --max_length 20 \
    --data_path ~/data/char_count
```

**Command-line Parameters**:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--total_number` | int | 10000 | Total examples to generate [char_count/create_dataset.py:90](). |
| `--min_length` | int | 5 | Minimum word length [char_count/create_dataset.py:91](). |
| `--max_length` | int | 20 | Maximum word length [char_count/create_dataset.py:92](). |
| `--data_path` | str | `~/data/char_count` | Output directory [char_count/create_dataset.py:93](). |

**Sources**: [char_count/create_dataset.py:86-101](), [char_count/README.md:37-41]()

### Code Entity Reference

| Entity | Location | Purpose |
|--------|----------|---------|
| `create_prompt_response()` | [char_count/create_dataset.py:34-83]() | Core logic for generating a single prompt and CoT response pair. |
| `generate_random_char()` | [char_count/create_dataset.py:30-31]() | Helper to sample characters from the lowercase alphabet. |
| `char_count_reward_function()` | [char_count/reward_function.py:22-34]() | Rule-based reward function that validates `solution_str` against `ground_truth`. |
| `math_reward.last_boxed_only_string()` | [char_count/reward_function.py:24]() | Utility to extract the final boxed answer from a model response. |

**Sources**: [char_count/create_dataset.py:30-83](), [char_count/reward_function.py:19-34]()

---

