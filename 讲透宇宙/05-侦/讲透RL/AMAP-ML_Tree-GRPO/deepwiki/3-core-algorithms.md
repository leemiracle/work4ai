<!-- source: DeepWiki mcp.deepwiki.com · repo AMAP-ML/Tree-GRPO · page 3 Core Algorithms · fetched 2026-12-07 -->

# Core Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [search_r1/llm_agent/generation.py](search_r1/llm_agent/generation.py)
- [search_r1/llm_agent/generation_ts.py](search_r1/llm_agent/generation_ts.py)

</details>



This document provides a comprehensive overview of the two reinforcement learning algorithms implemented in this repository: the baseline chain-based GRPO and the novel tree-search based Tree-GRPO. It explains their architectural differences, exploration strategies, and how they approach the problem of training LLM agents for question-answering tasks.

For detailed implementation of Tree-GRPO components, see [Tree-GRPO Algorithm](#3.1). For baseline GRPO details, see [Baseline GRPO Algorithm](#3.2). For shared utilities used by both algorithms, see [LLM Agent Components](#3.3).

## Algorithm Overview

The codebase implements two distinct approaches for training LLM agents using reinforcement learning with the Group Relative Policy Optimization (GRPO) objective:

| Algorithm | Manager Class | File Location | Rollout Strategy |
|-----------|--------------|---------------|------------------|
| **Baseline GRPO** | `LLMGenerationManager` | [search_r1/llm_agent/generation.py]() | Independent chain-based trajectories |
| **Tree-GRPO** | `LLMGenerationTreeSearchManager` | [search_r1/llm_agent/generation_ts.py]() | Tree-structured exploration with shared nodes |

Both algorithms generate multi-step reasoning trajectories following the ReAct pattern (reason → search → observe → repeat), but differ fundamentally in how they explore the action space and compute supervision signals.

**Sources:** [README.md:42-51](), [search_r1/llm_agent/generation.py:27-46](), [search_r1/llm_agent/generation_ts.py:37-58]()

## Architectural Comparison

The following diagram illustrates the high-level architectural difference between the two approaches:

```mermaid
graph TB
    subgraph GRPO["Baseline GRPO (LLMGenerationManager)"]
        GRPO_INPUT["Input Batch<br/>(batch_size prompts)"]
        GRPO_GEN["run_llm_loop()<br/>Independent Chain Generation"]
        GRPO_CHAIN1["Chain 1"]
        GRPO_CHAIN2["Chain 2"]
        GRPO_CHAIN3["Chain 3"]
        GRPO_CHAIN4["Chain 4"]
        GRPO_REWARD["Leaf-level Rewards<br/>(reward_fn)"]
        
        GRPO_INPUT --> GRPO_GEN
        GRPO_GEN --> GRPO_CHAIN1
        GRPO_GEN --> GRPO_CHAIN2
        GRPO_GEN --> GRPO_CHAIN3
        GRPO_GEN --> GRPO_CHAIN4
        GRPO_CHAIN1 --> GRPO_REWARD
        GRPO_CHAIN2 --> GRPO_REWARD
        GRPO_CHAIN3 --> GRPO_REWARD
        GRPO_CHAIN4 --> GRPO_REWARD
    end
    
    subgraph TreeGRPO["Tree-GRPO (LLMGenerationTreeSearchManager)"]
        TREE_INPUT["Input Batch<br/>(batch_size prompts)"]
        TREE_ROOT["Root Nodes<br/>(TreeNode instances)"]
        TREE_EXPAND["run_llm_loop_tree_search()<br/>Tree Expansion"]
        TREE_STRUCT["Tree Structure<br/>Shared Intermediate Nodes"]
        TREE_LEAF1["Leaf 1"]
        TREE_LEAF2["Leaf 2"]
        TREE_LEAF3["Leaf 3"]
        TREE_LEAF4["Leaf 4"]
        TREE_REWARD["Tree-based Rewards<br/>calculate_final_score_from_root()"]
        
        TREE_INPUT --> TREE_ROOT
        TREE_ROOT --> TREE_EXPAND
        TREE_EXPAND --> TREE_STRUCT
        TREE_STRUCT --> TREE_LEAF1
        TREE_STRUCT --> TREE_LEAF2
        TREE_STRUCT --> TREE_LEAF3
        TREE_STRUCT --> TREE_LEAF4
        TREE_LEAF1 --> TREE_REWARD
        TREE_LEAF2 --> TREE_REWARD
        TREE_LEAF3 --> TREE_REWARD
        TREE_LEAF4 --> TREE_REWARD
    end
```

**Sources:** [search_r1/llm_agent/generation.py:225-334](), [search_r1/llm_agent/generation_ts.py:554-708]()

## Chain-Based Rollout (GRPO Baseline)

The baseline GRPO algorithm is implemented in `LLMGenerationManager` and generates independent action chains for each training example.

### Generation Process

```mermaid
flowchart TD
    START["run_llm_loop()<br/>Entry Point"]
    INIT["Initialize State<br/>original_left_side, original_right_side<br/>active_mask, turns_stats"]
    LOOP_CHECK{"step < max_turns<br/>&& active_mask.sum() > 0"}
    
    GEN["_generate_with_gpu_padding()<br/>actor_rollout_wg.generate_sequences()"]
    POST["_postprocess_responses()<br/>Truncate at &lt;/search&gt; or &lt;/answer&gt;"]
    EXEC["execute_predictions()<br/>Parse action, call batch_search()"]
    UPDATE_ROLL["_update_rolling_state()<br/>Concatenate response + obs"]
    UPDATE_RIGHT["_update_right_side()<br/>Track full trajectory"]
    
    FINAL_GEN["Final Generation<br/>(if active_mask.sum() > 0)"]
    COMPOSE["_compose_final_output()<br/>Combine left_side + right_side"]
    OUTPUT["Return DataProto<br/>with input_ids, responses, meta_info"]
    
    START --> INIT
    INIT --> LOOP_CHECK
    LOOP_CHECK -->|Yes| GEN
    GEN --> POST
    POST --> EXEC
    EXEC --> UPDATE_ROLL
    UPDATE_ROLL --> UPDATE_RIGHT
    UPDATE_RIGHT --> LOOP_CHECK
    LOOP_CHECK -->|No| FINAL_GEN
    FINAL_GEN --> COMPOSE
    COMPOSE --> OUTPUT
```

### Key Characteristics

| Property | Implementation |
|----------|----------------|
| **Rollout Independence** | Each trajectory is generated independently with no shared computation |
| **Active Masking** | Sequences that produce `<answer>` are masked out via `active_mask` |
| **State Tracking** | `rollings` (DataProto) maintains left-padding for generation context |
| **Output Tracking** | `original_right_side` maintains right-padding for final trajectory |
| **Budget** | 4× computational cost compared to Tree-GRPO (as noted in README) |

The manager maintains two separate state representations:
- **Rolling State** (`rollings`): Left-padded input for next generation step, updated via [_update_rolling_state:95-120]()
- **Right Side** (`original_right_side`): Right-padded trajectory accumulation, updated via [_update_right_side:147-169]()

**Sources:** [search_r1/llm_agent/generation.py:225-334](), [search_r1/llm_agent/generation.py:95-169]()

## Tree-Based Rollout (Tree-GRPO)

The Tree-GRPO algorithm is implemented in `LLMGenerationTreeSearchManager` and organizes exploration as a tree structure with the `TreeNode` class.

### Tree Construction Parameters

The tree-search process is controlled by configuration parameters defined in `GenerationTreeSearchConfig`:

| Parameter | Type | Purpose | Location |
|-----------|------|---------|----------|
| `m` | int | Number of initial trees per prompt | [generation_ts.py:30]() |
| `n` | int | Number of nodes to expand per iteration | [generation_ts.py:31]() |
| `l` | int | Number of expansion iterations | [generation_ts.py:32]() |
| `k` | int | Number of leaf samples per tree for final output | [generation_ts.py:33]() |
| `reward_mode` | str | Reward computation strategy (`'tree_diff'` or `'base'`) | [generation_ts.py:34]() |
| `expand_mode` | str | Node selection strategy for expansion | [generation_ts.py:35]() |

### Tree Exploration Process

```mermaid
flowchart TB
    START["run_llm_loop_tree_search()<br/>Entry Point"]
    
    subgraph INIT["Step 1: Initialize m Trees"]
        CREATE_ROOT["Create TreeNode roots<br/>(batch_size instances)"]
        GEN_INIT["gen_action_chain()<br/>(gen_batch, root_list, turns_stats)"]
    end
    
    subgraph EXPAND["Step 2: Iterate l Times"]
        SELECT["root.get_expand_node(n, mode)<br/>Select n promising nodes"]
        BUILD_BATCH["Build expand_gen_batch<br/>from selected nodes"]
        GEN_EXPAND["gen_action_chain()<br/>(expand_gen_batch, expansion_node_list)"]
    end
    
    subgraph SAMPLE["Step 3: Sample Trajectories"]
        SAMPLE_LEAF["root.sample_leaf(k)<br/>Sample k leaves per tree"]
        STACK["Pad and stack:<br/>responses, turns_mask"]
    end
    
    subgraph REWARD["Step 4: Compute Rewards"]
        ORIG_SCORE["reward_fn(final_output)<br/>Get original scores"]
        SET_LEAF["node.set_leaf_original_score()"]
        CALC_TREE["root.calculate_final_score_from_root()<br/>DFS propagation"]
        GET_TOKEN["node.get_token_level_score_from_leaf()<br/>Token-level scores"]
    end
    
    OUTPUT["Return DataProto with<br/>token_level_scores"]
    CLEANUP["Delete trees<br/>root.delete_tree_from_root()"]
    
    START --> CREATE_ROOT
    CREATE_ROOT --> GEN_INIT
    GEN_INIT --> SELECT
    SELECT --> BUILD_BATCH
    BUILD_BATCH --> GEN_EXPAND
    GEN_EXPAND -->|"iteration < l"| SELECT
    GEN_EXPAND -->|"iteration == l"| SAMPLE_LEAF
    SAMPLE_LEAF --> STACK
    STACK --> ORIG_SCORE
    ORIG_SCORE --> SET_LEAF
    SET_LEAF --> CALC_TREE
    CALC_TREE --> GET_TOKEN
    GET_TOKEN --> OUTPUT
    OUTPUT --> CLEANUP
```

### Action Chain Generation

The `gen_action_chain()` method is the core subroutine that extends the tree from a list of nodes:

```mermaid
sequenceDiagram
    participant Caller
    participant gen_action_chain
    participant TreeNode
    participant LLM as actor_rollout_wg
    participant Search as execute_predictions
    
    Caller->>gen_action_chain: gen_batch, node_list, turns_stats
    
    loop For each node in node_list
        gen_action_chain->>TreeNode: Get responses, turns_mask from parent
        gen_action_chain->>gen_action_chain: Initialize original_right_side
    end
    
    loop step < max_turns
        gen_action_chain->>gen_action_chain: Check need_act_mask (turns_stats < max_turns)
        gen_action_chain->>LLM: generate_sequences(rollings_active)
        LLM-->>gen_action_chain: responses, infer_log_probs
        gen_action_chain->>Search: execute_predictions(responses_str)
        Search-->>gen_action_chain: next_obs, dones, valid_action
        
        gen_action_chain->>gen_action_chain: _update_rolling_state()
        gen_action_chain->>gen_action_chain: _update_right_side()
        
        loop For each active example i
            gen_action_chain->>TreeNode: Create child node with new state
            gen_action_chain->>TreeNode: parent.add_child(new_node)
        end
    end
    
    gen_action_chain->>Caller: Updated tree structure
```

**Sources:** [search_r1/llm_agent/generation_ts.py:279-553](), [search_r1/llm_agent/generation_ts.py:554-708]()

## Key Algorithmic Differences

### Computational Budget

The table below summarizes the computational efficiency difference:

| Metric | GRPO Baseline | Tree-GRPO | Ratio |
|--------|---------------|-----------|-------|
| Trajectories per prompt | 4 (typical) | 1 equivalent | 1:1 |
| Shared computation | None | Intermediate nodes shared across trajectories | High |
| Effective budget | 4× | 1× | **4:1** |

Tree-GRPO achieves comparable or better performance with 25% of the baseline computational cost by reusing intermediate reasoning steps across multiple trajectories.

**Sources:** [README.md:51]()

### Reward Computation

The two algorithms compute supervision signals differently:

| Algorithm | Reward Source | Granularity | Implementation |
|-----------|---------------|-------------|----------------|
| **GRPO** | Leaf scores only | Trajectory-level | Reward function applied to final output |
| **Tree-GRPO** | Differential tree scores | Token-level | Subtree score differences propagated via DFS |

Tree-GRPO's reward mechanism is implemented through:
1. Leaf scoring: [generation_ts.py:667-671]() calls `reward_fn(final_output)` to get original scores
2. Tree propagation: [generation_ts.py:674]() calls `root.calculate_final_score_from_root()` to compute subtree scores
3. Token-level extraction: [generation_ts.py:678]() calls `node.get_token_level_score_from_leaf()` to generate per-token supervision

**Sources:** [search_r1/llm_agent/generation_ts.py:664-681]()

### State Management

Both managers track generation state differently:

**GRPO Baseline:**
```python
# Left-padded rolling context for generation
rollings = DataProto.from_dict({
    'input_ids': new_input_ids[:, -max_len:],
    'position_ids': new_position_ids[:, -max_len:],
    'attention_mask': new_attention_mask[:, -max_len:]
})

# Right-padded trajectory for final output
original_right_side = {
    'responses': responses[:, :max_len], 
    'responses_with_info_mask': responses_with_info_mask[:, :max_len]
}
```

**Tree-GRPO:**
```python
# TreeNode maintains full state for each node in tree
TreeNode(
    tree_uid=tree_uid,
    node_uid=node_uid,
    prompts=prompts,
    input_ids=input_ids,
    responses=responses,
    responses_with_info_mask=responses_with_info_mask,
    turns_mask=turns_mask,
    parent_node=parent_node,
    depth=parent_node.depth+1,
    # ... other fields
)
```

**Sources:** [search_r1/llm_agent/generation.py:113-120](), [search_r1/llm_agent/generation.py:147-169](), [search_r1/llm_agent/generation_ts.py:426-445]()

## Shared Components

Both algorithms share several core components:

### TensorHelper Utility

Both managers use `TensorHelper` for tensor operations:

| Method | Purpose | Usage |
|--------|---------|-------|
| `concatenate_with_padding()` | Concatenate tensors with left-padding | Joining prompts, responses, observations |
| `create_attention_mask()` | Generate attention mask from input IDs | Creating masks for transformer inputs |
| `create_position_ids()` | Generate position IDs from attention mask | Creating positional embeddings |
| `cut_to_effective_len()` | Truncate to actual content length | Removing excess padding before generation |
| `pad_and_stack()` | Stack variable-length tensors with padding | Batching in tree-search |

**Sources:** [search_r1/llm_agent/generation.py:40-45](), [search_r1/llm_agent/generation_ts.py:52-57]()

### Action Execution Pipeline

Both algorithms use identical action parsing and execution:

```mermaid
flowchart LR
    RESP["LLM Responses<br/>(with tags)"]
    POST["postprocess_predictions()<br/>Parse &lt;search&gt; or &lt;answer&gt;"]
    BATCH["batch_search()<br/>(for search actions)"]
    FORMAT["_passages2string()<br/>Format retrieval results"]
    OBS["Observations<br/>(&lt;information&gt; tags)"]
    
    RESP --> POST
    POST --> BATCH
    BATCH --> FORMAT
    FORMAT --> OBS
```

The `execute_predictions()` method [generation.py:368-420]() and [generation_ts.py:742-798]() handles:
- Parsing `<search>query</search>` and `<answer>result</answer>` tags
- Batching search queries for efficiency
- Formatting retrieval results with `<information>` tags
- Tracking valid/invalid actions and search statistics

**Sources:** [search_r1/llm_agent/generation.py:368-490](), [search_r1/llm_agent/generation_ts.py:742-868]()

### Multi-GPU Padding

Both managers implement identical GPU padding logic in `_generate_with_gpu_padding()` to ensure batch sizes are divisible by the number of GPUs:

```python
# If batch_size % num_gpus != 0, pad with copies of first sequence
padding_size = num_gpus - (batch_size % num_gpus)
pad_sequence = v[0:1].repeat(padding_size, *[1] * (len(v.shape) - 1))
padded_batch[k] = torch.cat([v, pad_sequence], dim=0)

# After generation, trim padding from output
trimmed_batch = {k: v[:-padding_size] for k, v in padded_output.batch.items()}
```

**Sources:** [search_r1/llm_agent/generation.py:174-223](), [search_r1/llm_agent/generation_ts.py:222-271]()

## Configuration Classes

The two algorithms use different configuration dataclasses:

### GenerationConfig (GRPO)

```python
@dataclass
class GenerationConfig:
    max_turns: int                  # Maximum reasoning steps
    max_start_length: int           # Initial prompt context length
    max_prompt_length: int          # Total context window
    max_response_length: int        # Max tokens per LLM response
    max_obs_length: int             # Max tokens per observation
    num_gpus: int                   # GPU count for padding
    no_think_rl: bool = False       # Disable thinking (not used)
    search_url: str = None          # Retrieval server endpoint
    topk: int = 3                   # Top-k retrieval results
```

**Sources:** [search_r1/llm_agent/generation.py:15-25]()

### GenerationTreeSearchConfig (Tree-GRPO)

Extends `GenerationConfig` with tree-specific parameters:

```python
@dataclass
class GenerationTreeSearchConfig:
    # ... inherits all GenerationConfig fields ...
    m: int = 4                      # Initial trees per prompt
    n: int = 2                      # Nodes to expand per iteration
    l: int = 1                      # Expansion iterations
    k: int = 4                      # Leaf samples per tree
    reward_mode: str = 'tree_diff'  # Reward computation mode
    expand_mode: str = 'random'     # Node selection strategy
```

**Sources:** [search_r1/llm_agent/generation_ts.py:19-35]()

---

