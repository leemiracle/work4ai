<!-- source: DeepWiki mcp.deepwiki.com · repo AMAP-ML/Tree-GRPO · extra page Reward Mechanisms · fetched 2026-12-07 -->

# Reward Mechanisms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [search_r1/llm_agent/generation_ts.py](search_r1/llm_agent/generation_ts.py)
- [search_r1/llm_agent/tree_node.py](search_r1/llm_agent/tree_node.py)

</details>



This page describes how rewards are computed and propagated through the tree structure in Tree-GRPO. The reward system operates at two levels: computing original scores for complete trajectories (leaf nodes), and deriving token-level training signals from the tree structure.

For information about how the tree structure itself is built, see [Tree Node Structure](#3.1.2). For the overall tree search algorithm, see [Tree Search Manager](#3.1.1).

---

## Overview

The reward mechanisms in Tree-GRPO follow a multi-stage pipeline:

1. **Leaf Scoring**: Complete trajectories (leaf nodes) receive original scores from a reward function
2. **Score Aggregation**: Subtree scores are computed via depth-first search
3. **Differential Calculation**: Node-level scores are derived from subtree comparisons (optional)
4. **Token-Level Assignment**: Final training signals are mapped to individual tokens

The system supports two reward modes configured via `reward_mode` parameter:
- `'base'`: Used by Tree-GRPO, assigns original score to trajectory final token
- `'tree_diff'`: Computes differential rewards based on tree structure comparisons

---

## Reward Computation Pipeline

```mermaid
flowchart TB
    subgraph "Stage 1: Leaf Scoring"
        GEN["Tree Generation Complete<br/>LLMGenerationTreeSearchManager"]
        LEAVES["Leaf Nodes<br/>final_node_list"]
        REWARD_FN["reward_fn()<br/>External Reward Function"]
        ORIGINAL["original_scores<br/>Tensor[batch_size]"]
    end
    
    subgraph "Stage 2: Score Assignment"
        SET_SCORE["TreeNode.set_leaf_original_score()<br/>tree_node.py:175-179"]
        LEAF_NODES["Leaf Nodes<br/>node.original_score = score"]
    end
    
    subgraph "Stage 3: Tree Aggregation"
        DFS["TreeNode.dfs_subtree_leaf_score()<br/>tree_node.py:182-190"]
        SUBTREE["Subtree Scores<br/>node.subtree_leaf_score"]
    end
    
    subgraph "Stage 4: Differential Computation"
        CALC_FINAL["TreeNode.calculate_final_score_from_root()<br/>tree_node.py:192-222"]
        FINAL_SCORES["Final Scores<br/>node.final_score"]
    end
    
    subgraph "Stage 5: Token-Level Extraction"
        TOKEN_LEVEL["TreeNode.get_token_level_score_from_leaf()<br/>tree_node.py:224-259"]
        TOKEN_SCORES["token_level_scores<br/>Tensor[seq_len]"]
    end
    
    GEN --> LEAVES
    LEAVES --> REWARD_FN
    REWARD_FN --> ORIGINAL
    ORIGINAL --> SET_SCORE
    SET_SCORE --> LEAF_NODES
    LEAF_NODES --> DFS
    DFS --> SUBTREE
    SUBTREE --> CALC_FINAL
    CALC_FINAL --> FINAL_SCORES
    FINAL_SCORES --> TOKEN_LEVEL
    TOKEN_LEVEL --> TOKEN_SCORES
```

**Sources:** [search_r1/llm_agent/generation_ts.py:664-680](), [search_r1/llm_agent/tree_node.py:175-259]()

---

## Stage 1: Leaf Scoring

After tree expansion completes, the `LLMGenerationTreeSearchManager` samples `k` leaf nodes per tree and computes their original scores using the provided reward function.

```mermaid
sequenceDiagram
    participant TSM as LLMGenerationTreeSearchManager
    participant Root as Root Nodes
    participant Leaves as Leaf Nodes
    participant RF as reward_fn
    
    TSM->>Root: sample_leaf(k)
    Root->>Leaves: Return k leaves per tree
    TSM->>TSM: Construct final_output DataProto
    TSM->>RF: reward_fn(final_output)
    RF-->>TSM: original_scores, _
    loop For each leaf node
        TSM->>Leaves: set_leaf_original_score(score)
    end
```

The sampling and scoring process occurs in `run_llm_loop_tree_search()`:

| Step | Code Location | Description |
|------|---------------|-------------|
| Sample leaves | [generation_ts.py:632]() | Call `root.sample_leaf(k)` for each root |
| Collect responses | [generation_ts.py:636-643]() | Extract `responses`, `responses_with_info_mask`, `turns_mask` |
| Build output | [generation_ts.py:645-662]() | Construct `final_output` DataProto with all tensors |
| Compute scores | [generation_ts.py:667]() | `original_scores, _ = self.reward_fn(final_output)` |
| Assign to leaves | [generation_ts.py:668-670]() | `node.set_leaf_original_score(original_scores[i])` |

**Sources:** [search_r1/llm_agent/generation_ts.py:622-671]()

---

## Stage 2: Score Assignment

Each leaf node stores its original score via `set_leaf_original_score()`. This score represents the quality of the complete trajectory from root to leaf.

```python
def set_leaf_original_score(self, score: float):
    """Set the original score of the leaf"""
    self.original_score = score
```

The `original_score` attribute persists on the node and serves as the basis for all subsequent score computations.

**Sources:** [search_r1/llm_agent/tree_node.py:175-179]()

---

## Stage 3: Subtree Score Aggregation

Before computing final scores, the system aggregates leaf scores throughout the tree using depth-first search. This provides each node with the sum of all leaf scores in its subtree.

```mermaid
graph TB
    ROOT["Root Node<br/>subtree_leaf_score = 8.5"]
    N1["Node A<br/>subtree_leaf_score = 5.0"]
    N2["Node B<br/>subtree_leaf_score = 3.5"]
    L1["Leaf 1<br/>original_score = 2.0<br/>subtree_leaf_score = 2.0"]
    L2["Leaf 2<br/>original_score = 3.0<br/>subtree_leaf_score = 3.0"]
    L3["Leaf 3<br/>original_score = 1.5<br/>subtree_leaf_score = 1.5"]
    L4["Leaf 4<br/>original_score = 2.0<br/>subtree_leaf_score = 2.0"]
    
    ROOT --> N1
    ROOT --> N2
    N1 --> L1
    N1 --> L2
    N2 --> L3
    N2 --> L4
```

The recursive DFS algorithm:

```python
@staticmethod
def dfs_subtree_leaf_score(tmp_node: 'TreeNode') -> float:
    """Do dfs and compute the subtree leaf original score"""
    subtree_leaf_score = tmp_node.original_score
    for node in tmp_node.child_node:
        subtree_leaf_score += TreeNode.dfs_subtree_leaf_score(node)
    tmp_node.subtree_leaf_score = subtree_leaf_score
    return subtree_leaf_score
```

This is invoked from `calculate_final_score_from_root()`:

```python
# First do dfs and compute the subtree leaf original score
TreeNode.dfs_subtree_leaf_score(self)
```

**Sources:** [search_r1/llm_agent/tree_node.py:182-198]()

---

## Stage 4: Differential Score Computation

The `tree_diff` reward mode computes differential scores by comparing each node's subtree performance against its siblings and the global tree. This provides process-level supervision signals.

### Algorithm

For each non-leaf node in the tree:

1. **Compute node mean score**: `curr_score_mean = node.subtree_leaf_score / curr_leaf_num`
2. **Compute global mean**: `global_score_mean = root.subtree_leaf_score / total_leaf_num`
3. **Compute parent mean**: `parent_score_mean = parent.subtree_leaf_score / parent_leaf_num`
4. **Calculate differential**:
   - Global component: `global_score = curr_score_mean - global_score_mean` (set to 0.0)
   - Local component: `local_score = curr_score_mean - parent_score_mean`
   - Diff score: `diff_score = max(global_score + local_score - margin, 0.0)`
5. **Final score**: `final_score = (diff_score + curr_score_mean) / sqrt(curr_leaf_num)`

```mermaid
flowchart LR
    subgraph "Node Metrics"
        CLS["curr_leaf_num<br/>Leaves in subtree"]
        CSS["curr_score_mean<br/>Average leaf score"]
    end
    
    subgraph "Comparison Baselines"
        GLS["global_score_mean<br/>Entire tree average"]
        PLS["parent_score_mean<br/>Parent subtree average"]
    end
    
    subgraph "Differential Components"
        GC["global_score = 0.0<br/>(disabled)"]
        LC["local_score =<br/>curr_mean - parent_mean"]
        DIFF["diff_score =<br/>max(local_score - margin, 0)"]
    end
    
    subgraph "Final Computation"
        FS["final_score =<br/>(diff_score + curr_mean) /<br/>sqrt(curr_leaf_num)"]
    end
    
    CLS --> CSS
    CSS --> LC
    PLS --> LC
    LC --> DIFF
    DIFF --> FS
    CSS --> FS
    CLS --> FS
```

### Configuration Parameters

| Parameter | Default | Description |
|-----------|---------|-------------|
| `reward_mode` | `'base'` | Mode selection: `'base'` or `'tree_diff'` |
| `margin` | `0.1` | Minimum improvement threshold for differential rewards |

**Sources:** [search_r1/llm_agent/tree_node.py:192-222](), [search_r1/llm_agent/generation_ts.py:34]()

---

## Stage 5: Token-Level Score Extraction

The final stage converts node-level scores into token-level training signals. The approach differs based on `reward_mode`:

### Base Mode (Tree-GRPO)

In `'base'` mode, only the final token of the complete trajectory receives the original score:

```python
else:  # base mode
    valid_response_length = self.tensor_fn.create_attention_mask(self.responses).sum()
    final_token_level_scores[valid_response_length-1] = self.original_score
```

This assigns the leaf's `original_score` to the last valid token position.

### Tree-Diff Mode

In `'tree_diff'` mode, the method walks up the tree from the leaf, assigning each ancestor's `final_score` to the token range it generated:

```python
if self.reward_mode == 'tree_diff':
    valid_response_length_list = []
    scores_list = []
    node = self.parent_node
    while node:
        if node.is_root:
            break
        valid_response_length = self.tensor_fn.create_attention_mask(node.responses).sum()
        valid_response_length_list.append(valid_response_length)
        scores_list.append(node.final_score)
        node = node.parent_node
```

Token ranges are assigned using cumulative response lengths:

```python
for i in range(1, len(valid_response_length_list)):
    score = scores_list[i]
    l = valid_response_length_list[i-1]
    r = valid_response_length_list[i] - 1
    if l < r:
        final_token_level_scores[l:r] = score
```

```mermaid
graph TB
    subgraph "Token-Level Assignment Example"
        T0_10["Tokens 0-10<br/>score = 0.0<br/>(from root)"]
        T11_25["Tokens 11-25<br/>score = 0.5<br/>(from node A)"]
        T26_40["Tokens 26-40<br/>score = 0.8<br/>(from node B)"]
        T41["Token 41<br/>score = 2.0<br/>(leaf original)"]
    end
    
    ROOT["Root Node"]
    NA["Node A<br/>final_score = 0.5"]
    NB["Node B<br/>final_score = 0.8"]
    LEAF["Leaf<br/>original_score = 2.0"]
    
    ROOT --> NA
    NA --> NB
    NB --> LEAF
    
    ROOT -.generates.-> T0_10
    NA -.generates.-> T11_25
    NB -.generates.-> T26_40
    LEAF -.generates.-> T41
```

**Sources:** [search_r1/llm_agent/tree_node.py:224-259]()

---

## Integration with Training Pipeline

The token-level scores are returned as part of the `final_output` DataProto and used directly for policy optimization:

```python
# In run_llm_loop_tree_search()
final_token_level_scores_list = []
for node in final_node_list:
    final_token_level_scores_list.append(node.get_token_level_score_from_leaf())
final_token_level_scores = self.tensor_fn.pad_and_stack(
    final_token_level_scores_list, pad_to_left=False, pad_value=0.0
)
final_output.batch['token_level_scores'] = final_token_level_scores
```

The resulting tensor has shape `[batch_size, seq_len]` where each position contains the reward signal for that token.

### Batch Structure

The final output is organized as `BS x M x K` where:
- `BS`: Original batch size
- `M`: Number of initial trees (`config.m`)
- `K`: Number of sampled leaves per tree (`config.k`)

All `M x K` trajectories for a given prompt share the same `tree_uid` to enable tree-level comparisons.

**Sources:** [search_r1/llm_agent/generation_ts.py:676-681](), [search_r1/llm_agent/generation_ts.py:701]()

---

## Reward Mode Comparison

| Aspect | Base Mode | Tree-Diff Mode |
|--------|-----------|----------------|
| **Usage** | Tree-GRPO training | Experimental differential rewards |
| **Score Assignment** | Only final token | All tokens from ancestors |
| **Requires Tree Structure** | No | Yes (uses `calculate_final_score_from_root()`) |
| **Supervision Signal** | Trajectory-level | Process-level (step-by-step) |
| **Implementation** | [tree_node.py:256-257]() | [tree_node.py:231-253]() |
| **Configuration** | `reward_mode='base'` | `reward_mode='tree_diff'` |

The base mode is simpler and aligns with standard GRPO-style reward assignment, while tree-diff mode attempts to provide finer-grained supervision by rewarding good intermediate steps.

**Sources:** [search_r1/llm_agent/tree_node.py:224-259](), [search_r1/llm_agent/generation_ts.py:34]()

---

## Key Classes and Methods

### LLMGenerationTreeSearchManager

| Method | Location | Purpose |
|--------|----------|---------|
| `run_llm_loop_tree_search()` | [generation_ts.py:554-708]() | Main orchestration of tree search and reward computation |
| Leaf sampling | [generation_ts.py:632]() | Calls `root.sample_leaf(k)` |
| Reward computation | [generation_ts.py:667]() | Invokes external `reward_fn` |
| Score assignment | [generation_ts.py:668-671]() | Sets `original_score` on leaves |
| Tree-based scoring | [generation_ts.py:673-674]() | Calls `calculate_final_score_from_root()` |
| Token-level extraction | [generation_ts.py:676-679]() | Calls `get_token_level_score_from_leaf()` |

### TreeNode

| Method | Location | Purpose |
|--------|----------|---------|
| `set_leaf_original_score()` | [tree_node.py:175-179]() | Store reward function output |
| `dfs_subtree_leaf_score()` | [tree_node.py:182-190]() | Aggregate scores via DFS |
| `calculate_final_score_from_root()` | [tree_node.py:192-222]() | Compute differential rewards |
| `get_token_level_score_from_leaf()` | [tree_node.py:224-259]() | Extract training signals |

**Sources:** [search_r1/llm_agent/generation_ts.py:554-708](), [search_r1/llm_agent/tree_node.py:175-259]()

---

## Configuration

Reward-related configuration in `GenerationTreeSearchConfig`:

```python
@dataclass
class GenerationTreeSearchConfig:
    k: int = 4  # Number of final selected samples per tree
    reward_mode: str = 'tree_diff'  # 'base' or 'tree_diff'
    # ... other fields
```

The `TreeNode` also accepts configuration:

```python
def __init__(
    self,
    # ... other parameters
    reward_mode: str = 'base',
    margin: float = 0.1,  # For tree_diff mode
    # ...
):
```

**Sources:** [search_r1/llm_agent/generation_ts.py:19-36](), [search_r1/llm_agent/tree_node.py:22-46]()

---

