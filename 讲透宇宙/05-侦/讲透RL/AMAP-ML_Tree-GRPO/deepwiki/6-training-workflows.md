<!-- source: DeepWiki mcp.deepwiki.com · repo AMAP-ML/Tree-GRPO · page 6 Training Workflows · fetched 2026-12-07 -->

# Training Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [search_r1/llm_agent/generation.py](search_r1/llm_agent/generation.py)
- [search_r1/llm_agent/generation_ts.py](search_r1/llm_agent/generation_ts.py)

</details>



## Purpose and Scope

This page describes the end-to-end training workflows for both Tree-GRPO and baseline GRPO reinforcement learning approaches. It covers the execution flow, configuration parameters, and the integration of generation managers, retrieval services, and the veRL framework. 

For details about the underlying algorithms and tree structures, see [Core Algorithms](#3). For data preparation before training, see [Data Processing](#4). For retrieval service setup required before training, see [Retrieval Services](#5).

## Training Architecture Overview

The training workflow integrates three major components: the veRL framework for distributed RL training, generation managers for rollout execution, and retrieval services for providing external information to the agent.

```mermaid
graph TB
    subgraph "Input Layer"
        DATA["Processed Parquet Files<br/>data/*.parquet"]
        CONFIG["Training Configuration<br/>YAML files"]
    end
    
    subgraph "veRL Framework"
        TRAINER["RayPPOTrainer<br/>verl.trainer.ppo.ray_trainer"]
        ACTOR["ActorRolloutRefWorker<br/>verl.workers.fsdp_workers"]
        REWARD["RewardManager<br/>verl.trainer.main_ppo_format"]
    end
    
    subgraph "Generation Managers"
        GRPO_GEN["LLMGenerationManager<br/>generation.py"]
        TREE_GEN["LLMGenerationTreeSearchManager<br/>generation_ts.py"]
    end
    
    subgraph "Retrieval Layer"
        SEARCH["Retrieval Server<br/>HTTP endpoint"]
    end
    
    subgraph "Output Layer"
        CKPT["Model Checkpoints<br/>veRL format"]
        LOGS["Training Logs<br/>SwanLab"]
    end
    
    DATA --> TRAINER
    CONFIG --> TRAINER
    TRAINER --> ACTOR
    TRAINER --> REWARD
    
    ACTOR --> GRPO_GEN
    ACTOR --> TREE_GEN
    
    GRPO_GEN --> SEARCH
    TREE_GEN --> SEARCH
    
    REWARD --> TRAINER
    GRPO_GEN --> REWARD
    TREE_GEN --> REWARD
    
    TRAINER --> CKPT
    TRAINER --> LOGS
```

**Sources:** [README.md:100-124](), [search_r1/llm_agent/generation.py:1-491](), [search_r1/llm_agent/generation_ts.py:1-869]()

## Training Execution Flow

Both training approaches follow a similar high-level loop but differ in how they generate rollout trajectories. The workflow proceeds through data loading, rollout generation, reward computation, and policy optimization.

```mermaid
sequenceDiagram
    participant Script as "Training Script<br/>train_*.sh"
    participant Trainer as "RayPPOTrainer"
    participant GenMgr as "Generation Manager<br/>(GRPO or Tree-GRPO)"
    participant Actor as "ActorRolloutRefWorker"
    participant Search as "Retrieval Server"
    participant Reward as "RewardManager"
    
    Script->>Trainer: Initialize with config
    Trainer->>Actor: init_model()
    Trainer->>GenMgr: Create manager instance
    
    loop Training Epochs
        Trainer->>GenMgr: Generate rollouts(batch)
        GenMgr->>Actor: generate_sequences()
        Actor-->>GenMgr: Response tokens
        GenMgr->>Search: batch_search(queries)
        Search-->>GenMgr: Retrieved documents
        GenMgr-->>Trainer: DataProto with trajectories
        
        Trainer->>Reward: Compute rewards(trajectories)
        Reward-->>Trainer: Token-level scores
        
        Trainer->>Actor: update_policy(gradients)
        Trainer->>Script: Log metrics to SwanLab
    end
    
    Trainer->>Script: Save checkpoint
```

**Sources:** [README.md:115-124](), [search_r1/llm_agent/generation.py:225-334](), [search_r1/llm_agent/generation_ts.py:554-708]()

## Shared Configuration Parameters

Both training approaches share common configuration parameters while Tree-GRPO introduces additional tree-search specific settings.

| Parameter | Type | GRPO | Tree-GRPO | Description |
|-----------|------|------|-----------|-------------|
| `max_turns` | int | ✓ | ✓ | Maximum action turns per trajectory |
| `max_start_length` | int | ✓ | ✓ | Maximum length of initial prompt |
| `max_prompt_length` | int | ✓ | ✓ | Maximum total prompt length during rollout |
| `max_response_length` | int | ✓ | ✓ | Maximum tokens per LLM response |
| `max_obs_length` | int | ✓ | ✓ | Maximum length of search observations |
| `num_gpus` | int | ✓ | ✓ | Number of GPUs for generation |
| `search_url` | str | ✓ | ✓ | HTTP endpoint for retrieval service |
| `topk` | int | ✓ | ✓ | Number of documents to retrieve |
| `m` | int | - | ✓ | Number of initial trees per prompt |
| `n` | int | - | ✓ | Number of nodes to expand per iteration |
| `l` | int | - | ✓ | Number of expansion iterations |
| `k` | int | - | ✓ | Number of final samples per tree |
| `reward_mode` | str | - | ✓ | Reward computation mode (`'base'` or `'tree_diff'`) |
| `expand_mode` | str | - | ✓ | Node expansion strategy (`'random'` or other) |

**Sources:** [search_r1/llm_agent/generation.py:16-25](), [search_r1/llm_agent/generation_ts.py:19-36]()

## 6.1 Tree-GRPO Training

Tree-GRPO training uses the `LLMGenerationTreeSearchManager` to explore action spaces through tree-structured rollouts with shared computation across related trajectories.

### Execution Command

```bash
conda activate treegrpo
bash train_multihopqa_tree_search.sh
```

**Sources:** [README.md:121-124]()

### Tree-GRPO Generation Workflow

The tree-search generation process consists of three phases: initial tree construction, iterative expansion, and final trajectory sampling.

```mermaid
graph TB
    subgraph "Phase 1: Initial Trees"
        BATCH["Input Batch<br/>BS prompts"]
        ROOT["Create Root Nodes<br/>TreeNode (m per prompt)"]
        INIT_GEN["gen_action_chain()<br/>Generate m chains"]
        INIT_TREES["m Trees Constructed"]
        
        BATCH --> ROOT
        ROOT --> INIT_GEN
        INIT_GEN --> INIT_TREES
    end
    
    subgraph "Phase 2: Expansion (l iterations)"
        SELECT["get_expand_node(n)<br/>Select n nodes per tree"]
        EXPAND_GEN["gen_action_chain()<br/>Expand from n nodes"]
        UPDATE_TREE["Update TreeNode children"]
        
        INIT_TREES --> SELECT
        SELECT --> EXPAND_GEN
        EXPAND_GEN --> UPDATE_TREE
        UPDATE_TREE -.iterate.-> SELECT
    end
    
    subgraph "Phase 3: Sampling & Scoring"
        SAMPLE["sample_leaf(k)<br/>Sample k leaves per tree"]
        REWARD["reward_fn()<br/>Compute original scores"]
        PROPAGATE["calculate_final_score_from_root()<br/>DFS score propagation"]
        TOKEN_SCORES["get_token_level_score_from_leaf()<br/>Token-level rewards"]
        
        UPDATE_TREE --> SAMPLE
        SAMPLE --> REWARD
        REWARD --> PROPAGATE
        PROPAGATE --> TOKEN_SCORES
    end
    
    OUTPUT["DataProto with<br/>token_level_scores"]
    TOKEN_SCORES --> OUTPUT
```

**Sources:** [search_r1/llm_agent/generation_ts.py:554-708]()

### Tree-GRPO Key Methods

The `LLMGenerationTreeSearchManager` class in [search_r1/llm_agent/generation_ts.py:37-869]() implements tree-search rollout logic:

- **`run_llm_loop_tree_search()`** [554-708](): Main entry point that orchestrates the three-phase tree construction and sampling process
- **`gen_action_chain()`** [279-553](): Generates action sequences from specified nodes, creating child nodes in the tree structure
- **`_generate_with_gpu_padding()`** [222-271](): Handles multi-GPU generation with proper batch padding
- **`execute_predictions()`** [742-798](): Processes LLM responses to extract search/answer actions and queries retrieval service
- **`batch_search()`** [831-841](): Batches search queries to the retrieval HTTP endpoint

The tree structure is maintained through `TreeNode` objects (see [Tree Node Structure](#3.1.2)) which track parent-child relationships, accumulated states, and reward scores.

**Sources:** [search_r1/llm_agent/generation_ts.py:37-869]()

### Tree-GRPO Configuration Example

```python
GenerationTreeSearchConfig(
    max_turns=3,              # Max action turns per trajectory
    max_start_length=2048,    # Initial prompt length
    max_prompt_length=4096,   # Total context length
    max_response_length=500,  # LLM response tokens
    max_obs_length=500,       # Search result tokens
    num_gpus=2,               # GPUs for generation
    search_url="http://127.0.0.1:8000/retrieve",
    topk=3,                   # Documents per search
    m=4,                      # Initial trees
    n=2,                      # Nodes to expand
    l=1,                      # Expansion iterations
    k=4,                      # Samples per tree
    reward_mode='tree_diff',  # Differential rewards
    expand_mode='random',     # Expansion strategy
)
```

**Sources:** [search_r1/llm_agent/generation_ts.py:19-36]()

### Computational Budget

Tree-GRPO's computational advantage comes from shared exploration. Given configuration `(m, n, l, k)`:

- **Total trajectories generated**: `m + (m × n × l)` expansion chains
- **Final training samples**: `m × k` trajectories (if `m` prompts)
- **Effective batch size**: Same as baseline GRPO with 4× rollout budget when `k=4` and `m × (1 + n × l) ≈ 1/4 × baseline_rollouts`

For example, with `m=4, n=2, l=1, k=4`:
- Generates: 4 initial + (4 × 2 × 1) = 12 chains
- Produces: 4 × 4 = 16 final samples
- Equivalent to baseline GRPO with 16 independent chains but using only 12 generation calls

**Sources:** [README.md:42-51]()

## 6.2 Baseline GRPO Training

Baseline GRPO training uses the `LLMGenerationManager` to generate independent chain-based trajectories without tree structure.

### Execution Command

```bash
conda activate treegrpo
bash train_multihopqa_grpo.sh
```

**Sources:** [README.md:115-119]()

### GRPO Generation Workflow

The chain-based generation process executes a sequential loop of LLM generation and environment interaction for each trajectory independently.

```mermaid
graph TB
    subgraph "Sequential Generation Loop"
        BATCH["Input Batch<br/>BS × group_size prompts"]
        INIT["Initialize rolling state<br/>DataProto"]
        
        LOOP_START{"step < max_turns<br/>AND active_mask.sum() > 0"}
        
        GEN["actor_rollout_wg.generate_sequences()<br/>Get LLM responses"]
        PARSE["_postprocess_responses()<br/>Extract search/answer actions"]
        SEARCH["batch_search()<br/>Query retrieval service"]
        UPDATE["_update_rolling_state()<br/>Append response + observation"]
        
        FINAL["Final generation<br/>(if active trajectories remain)"]
        COMPOSE["_compose_final_output()<br/>Create DataProto"]
    end
    
    BATCH --> INIT
    INIT --> LOOP_START
    LOOP_START -->|Yes| GEN
    GEN --> PARSE
    PARSE --> SEARCH
    SEARCH --> UPDATE
    UPDATE --> LOOP_START
    LOOP_START -->|No| FINAL
    FINAL --> COMPOSE
    
    OUTPUT["DataProto with<br/>responses, attention_mask,<br/>position_ids"]
    COMPOSE --> OUTPUT
```

**Sources:** [search_r1/llm_agent/generation.py:225-334]()

### GRPO Key Methods

The `LLMGenerationManager` class in [search_r1/llm_agent/generation.py:27-491]() implements chain-based rollout logic:

- **`run_llm_loop()`** [225-334](): Main generation loop that iteratively generates responses and updates states
- **`_update_rolling_state()`** [95-120](): Concatenates new responses and observations to maintain conversation context
- **`_update_right_side()`** [147-169](): Tracks response sequences separately with information masking
- **`execute_predictions()`** [368-420](): Interprets LLM outputs and executes search actions
- **`batch_search()`** [453-463](): Sends batched search queries to retrieval service

Unlike Tree-GRPO, each trajectory is independent with no shared computation between rollouts.

**Sources:** [search_r1/llm_agent/generation.py:27-491]()

### GRPO Configuration Example

```python
GenerationConfig(
    max_turns=4,              # Max action turns per trajectory
    max_start_length=2048,    # Initial prompt length
    max_prompt_length=4096,   # Total context length
    max_response_length=500,  # LLM response tokens
    max_obs_length=500,       # Search result tokens
    num_gpus=2,               # GPUs for generation
    search_url="http://127.0.0.1:8000/retrieve",
    topk=3,                   # Documents per search
    no_think_rl=False,        # Include reasoning tokens
)
```

**Sources:** [search_r1/llm_agent/generation.py:16-25]()

### Computational Characteristics

For baseline GRPO:
- Each trajectory is generated independently
- Total generation calls = batch_size × group_size
- No computation sharing between trajectories
- Typically requires group_size=4 for robust policy gradients

**Sources:** [README.md:42-51](), [search_r1/llm_agent/generation.py:225-334]()

## Training Data Flow

Both approaches process training data through the same pipeline, differing only in rollout generation strategy.

```mermaid
graph LR
    subgraph "Data Loading"
        PARQUET["Parquet Files<br/>with prompts & ground_truth"]
        BATCH["DataProto Batch<br/>input_ids, attention_mask,<br/>position_ids"]
    end
    
    subgraph "Rollout Generation"
        GRPO["LLMGenerationManager<br/>Independent chains"]
        TREE["LLMGenerationTreeSearchManager<br/>Tree exploration"]
    end
    
    subgraph "Reward Computation"
        REWARD_FN["RewardManager<br/>verl.trainer.main_ppo_format"]
        SCORES["Token-level Scores<br/>Tensor"]
    end
    
    subgraph "Policy Update"
        POLICY["ActorRolloutRefWorker<br/>update_policy()"]
    end
    
    PARQUET --> BATCH
    BATCH --> GRPO
    BATCH --> TREE
    
    GRPO --> REWARD_FN
    TREE --> REWARD_FN
    
    REWARD_FN --> SCORES
    SCORES --> POLICY
```

**Sources:** [search_r1/llm_agent/generation.py:225-334](), [search_r1/llm_agent/generation_ts.py:554-708]()

## Training Output

Both training approaches produce:

1. **Model Checkpoints**: Saved in veRL format at specified intervals, can be converted to Hugging Face format (see [Checkpoint Conversion](#7.1))
2. **Training Logs**: Tracked in SwanLab dashboard showing metrics like reward mean/max/min, turns statistics, valid action ratios
3. **Evaluation Metrics**: Computed on test sets for NQ, TriviaQA, PopQA (single-hop) and HotpotQA, 2WikiMultihopQA, MuSiQue, Bamboogle (multi-hop)

Performance results show Tree-GRPO consistently outperforms baseline GRPO while using only 25% of the computational budget:

| Method | Avg3 (single-hop) | Avg4 (multi-hop) | Relative Compute |
|--------|-------------------|------------------|------------------|
| GRPO (Qwen2.5-3b) | 48.1 | 31.8 | 100% (4× rollouts) |
| Tree-GRPO (Qwen2.5-3b) | 50.0 | 36.8 | 25% (1× rollouts) |

**Sources:** [README.md:126-141]()

---

