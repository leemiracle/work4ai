<!-- source: DeepWiki mcp.deepwiki.com · repo AMAP-ML/Tree-GRPO · extra page Tree Node Structure · fetched 2026-12-07 -->

# Tree Node Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [search_r1/llm_agent/tree_node.py](search_r1/llm_agent/tree_node.py)

</details>



## Purpose and Scope

The `TreeNode` class ([search_r1/llm_agent/tree_node.py:21-314]()) is the fundamental data structure that maintains the search tree in Tree-GRPO's exploration process. Each node represents a state in the ReAct reasoning trajectory, storing both the LLM's generation state (prompts, responses, attention masks) and tree metadata (parent/child relationships, scores, depth). This structure enables the Tree-GRPO algorithm to organize multiple reasoning trajectories into a shared tree, compute differential rewards across branches, and efficiently sample training data.

For information about how these tree nodes are created and managed during the search process, see [Tree Search Manager](#3.1.1). For details on how rewards are calculated and propagated through the tree, see [Reward Mechanisms](#3.1.3).

---

## TreeNode Data Structure

The `TreeNode` class encapsulates three categories of information: **identifiers**, **tensor state**, and **tree metadata**.

### Node Identifiers

| Attribute | Type | Purpose |
|-----------|------|---------|
| `tree_uid` | `str` | Identifier for the root question/prompt that originated this tree |
| `node_uid` | `str` | Unique identifier for this specific node within the tree |

**Sources:** [search_r1/llm_agent/tree_node.py:24-25](), [search_r1/llm_agent/tree_node.py:48-49]()

### Tensor State Attributes

These tensors store the LLM's generation state at this node in the search tree:

| Attribute | Type | Purpose |
|-----------|------|---------|
| `prompts` | `torch.Tensor` | Original input prompt (same across all nodes in a tree) |
| `input_ids` | `torch.Tensor` | Left-part input tokens during rollout at this node |
| `attention_mask` | `torch.Tensor` | Attention mask for the left-part input |
| `position_ids` | `torch.Tensor` | Position IDs for the left-part input |
| `responses` | `torch.Tensor` | Right-part generated tokens from this node |
| `responses_with_info_mask` | `torch.Tensor` | Response tokens with information masking applied |
| `turns_mask` | `torch.Tensor` | Mask indicating turn boundaries in multi-turn generation |

**Sources:** [search_r1/llm_agent/tree_node.py:26-32](), [search_r1/llm_agent/tree_node.py:51-57]()

### Tree Hierarchy Attributes

| Attribute | Type | Purpose |
|-----------|------|---------|
| `parent_node` | `TreeNode` or `None` | Reference to parent node (None for root) |
| `_child_node` | `list[TreeNode]` | List of child nodes |
| `is_root` | `bool` | Whether this is a root node |
| `is_leaf` | `bool` | Whether this is a leaf node (terminal state) |
| `depth` | `int` | Depth in the tree (0 for root) |
| `is_active` | `bool` | Whether this node is still actively being expanded |

**Sources:** [search_r1/llm_agent/tree_node.py:35-36](), [search_r1/llm_agent/tree_node.py:62-70]()

### Scoring and Reward Attributes

| Attribute | Type | Purpose |
|-----------|------|---------|
| `original_score` | `float` | Raw reward score for leaf nodes |
| `final_score` | `float` | Processed score after diff-based computation |
| `subtree_leaf_score` | `float` | Aggregated original scores of all leaves in subtree |
| `log_prob_node` | `float` | Log probability at this node |
| `log_prob_list` | `list[float]` | List of log probabilities along the path |
| `reward_mode` | `str` | Reward computation mode ('base' or 'tree_diff') |
| `margin` | `float` | Margin parameter for diff-based rewards |

**Sources:** [search_r1/llm_agent/tree_node.py:33-34](), [search_r1/llm_agent/tree_node.py:43-45](), [search_r1/llm_agent/tree_node.py:59-60](), [search_r1/llm_agent/tree_node.py:72-78]()

### Statistics Tracking

| Attribute | Type | Purpose |
|-----------|------|---------|
| `valid_action_stats` | `int` | Count of valid actions taken |
| `valid_search_stats` | `int` | Count of valid search operations performed |

**Sources:** [search_r1/llm_agent/tree_node.py:38-39](), [search_r1/llm_agent/tree_node.py:67-68]()

---

## TreeNode Class Architecture

```mermaid
classDiagram
    class TreeNode {
        +str tree_uid
        +str node_uid
        +Tensor prompts
        +Tensor input_ids
        +Tensor attention_mask
        +Tensor position_ids
        +Tensor responses
        +Tensor responses_with_info_mask
        +Tensor turns_mask
        +float log_prob_node
        +list log_prob_list
        +TreeNode parent_node
        -list _child_node
        +bool is_root
        +bool is_leaf
        +bool is_active
        +int depth
        +float original_score
        +float final_score
        +float subtree_leaf_score
        +str reward_mode
        +float margin
        
        +add_child(child_node)
        +get_subtree_nodes() list
        +get_subtree_leaves_num() int
        +get_expand_node(n, mode) list
        +sample_leaf(n) list
        +set_leaf_original_score(score)
        +dfs_subtree_leaf_score(node) float
        +calculate_final_score_from_root()
        +get_token_level_score_from_leaf() Tensor
        -_prune_subtree(candidate_uid_set) bool
        +delete_tree_from_root()
    }
    
    TreeNode "1" --> "0..*" TreeNode : child_node
    TreeNode "0..1" --> "1" TreeNode : parent_node
```

**Sources:** [search_r1/llm_agent/tree_node.py:21-314]()

---

## Tree Hierarchy Management

### Parent-Child Relationships

The tree structure is maintained through bidirectional parent-child links. Each node has exactly one parent (except the root) and zero or more children.

```mermaid
graph TD
    Root["TreeNode(root)
    is_root=true
    depth=0"]
    
    Child1["TreeNode(child1)
    parent_node=root
    depth=1"]
    
    Child2["TreeNode(child2)
    parent_node=root
    depth=1"]
    
    Grandchild1["TreeNode(grandchild1)
    parent_node=child1
    depth=2
    is_leaf=true"]
    
    Grandchild2["TreeNode(grandchild2)
    parent_node=child1
    depth=2
    is_leaf=true"]
    
    Root --> Child1
    Root --> Child2
    Child1 --> Grandchild1
    Child1 --> Grandchild2
```

**Sources:** [search_r1/llm_agent/tree_node.py:62-63]()

### Adding Children

The `add_child` method ([search_r1/llm_agent/tree_node.py:103-108]()) safely adds a child node with validation to prevent circular references:

```python
def add_child(self, child_node: 'TreeNode'):
    if child_node is self:
        raise ValueError("A node cannot be its own child")
    if child_node.node_uid == self.node_uid:
        raise ValueError("node_uid same!! A node cannot be its own child")
    self._child_node.append(child_node)
```

The `child_node` property includes a setter ([search_r1/llm_agent/tree_node.py:86-101]()) with debug warnings to track direct assignments, which can be problematic during tree manipulation.

**Sources:** [search_r1/llm_agent/tree_node.py:82-108]()

### Tree Traversal

The `get_subtree_nodes` method ([search_r1/llm_agent/tree_node.py:110-120]()) performs breadth-first traversal to collect all descendant nodes:

```python
def get_subtree_nodes(self):
    """
    Dynamically get all descendant nodes by traversing the tree
    """
    nodes = []
    nodes_to_visit = list(self.child_node)  # from child nodes
    while nodes_to_visit:
        current_node = nodes_to_visit.pop(0)
        nodes.append(current_node)
        nodes_to_visit.extend(current_node.child_node)
    return nodes
```

This enables iteration over the entire subtree for operations like reward computation and node selection.

**Sources:** [search_r1/llm_agent/tree_node.py:110-120]()

---

## Node Selection and Tree Pruning

### Expansion Node Selection

The `get_expand_node` method ([search_r1/llm_agent/tree_node.py:132-143]()) selects nodes for further expansion during tree search:

```mermaid
graph TB
    subgraph "Candidate Pool Construction"
        Root["Root Node"]
        AllSubtree["get_subtree_nodes()"]
        FilterNonLeaf["Filter: !is_leaf"]
        CandidateSet["candidate_set = [root] + non-leaf nodes"]
    end
    
    subgraph "Random Sampling"
        RandomChoice["random.choices(candidate_set, k=n)"]
        Result["Return n selected nodes"]
    end
    
    Root --> AllSubtree
    AllSubtree --> FilterNonLeaf
    FilterNonLeaf --> CandidateSet
    CandidateSet --> RandomChoice
    RandomChoice --> Result
```

The method currently uses random selection (`mode='random'`), but the structure allows for future implementation of alternative selection strategies.

**Sources:** [search_r1/llm_agent/tree_node.py:132-143]()

### Leaf Sampling and Pruning

The `sample_leaf` method ([search_r1/llm_agent/tree_node.py:145-173]()) implements a two-phase process:

1. **Sampling Phase:** Randomly select `n` leaf nodes from all available leaves
2. **Pruning Phase:** Remove all branches that don't lead to selected leaves

```mermaid
flowchart TD
    Start["sample_leaf(n)"] --> CollectLeaves["Collect all leaf node UIDs"]
    CollectLeaves --> Validate{"|leaves| >= n ?"}
    Validate -->|No| Error["AssertionError"]
    Validate -->|Yes| Shuffle["Shuffle leaf UIDs"]
    Shuffle --> SelectN["Select first n UIDs"]
    SelectN --> Prune["_prune_subtree(selected_uids)"]
    Prune --> Collect["Collect remaining leaf nodes"]
    Collect --> Return["Return leaf nodes"]
```

The pruning operation ([search_r1/llm_agent/tree_node.py:261-283]()) recursively traverses the tree bottom-up, keeping only nodes that either:
- Are in the selected leaf set, OR
- Have at least one surviving child

**Sources:** [search_r1/llm_agent/tree_node.py:145-173](), [search_r1/llm_agent/tree_node.py:261-283]()

---

## Reward Computation and Propagation

Tree-GRPO supports two reward modes: **base mode** (used in standard Tree-GRPO) and **tree_diff mode** (differential rewards).

### Setting Leaf Scores

Leaf nodes receive their original scores from the reward function via `set_leaf_original_score` ([search_r1/llm_agent/tree_node.py:175-179]()):

```python
def set_leaf_original_score(self, score: float):
    """
    Set the original score of the leaf
    """
    self.original_score = score
```

**Sources:** [search_r1/llm_agent/tree_node.py:175-179]()

### Subtree Score Aggregation (DFS)

The static method `dfs_subtree_leaf_score` ([search_r1/llm_agent/tree_node.py:182-190]()) performs depth-first traversal to aggregate leaf scores:

```mermaid
graph TB
    subgraph "DFS Traversal"
        Node["Current Node"] --> InitScore["subtree_score = node.original_score"]
        InitScore --> ForEachChild["For each child node"]
        ForEachChild --> RecursiveCall["subtree_score += dfs_subtree_leaf_score(child)"]
        RecursiveCall --> Store["node.subtree_leaf_score = subtree_score"]
        Store --> Return["Return subtree_score"]
    end
```

This bottom-up aggregation enables parent nodes to know the sum of all leaf scores in their subtree.

**Sources:** [search_r1/llm_agent/tree_node.py:182-190]()

### Differential Reward Calculation

The `calculate_final_score_from_root` method ([search_r1/llm_agent/tree_node.py:192-222]()) computes diff-based rewards using both global and local comparisons:

```mermaid
flowchart TD
    Start["calculate_final_score_from_root()"] --> DFS["Call dfs_subtree_leaf_score(root)"]
    DFS --> GlobalMean["global_mean = root.subtree_score / total_leaves"]
    GlobalMean --> Iterate["For each node in subtree"]
    
    Iterate --> CalcCurrMean["curr_mean = node.subtree_score / node_leaves"]
    CalcCurrMean --> GlobalScore["global_score = curr_mean - global_mean<br/>(set to 0 in code)"]
    GlobalScore --> ParentMean["parent_mean = parent.subtree_score / parent_leaves"]
    ParentMean --> LocalScore["local_score = curr_mean - parent_mean"]
    LocalScore --> DiffScore["diff_score = global_score + local_score"]
    DiffScore --> ApplyMargin["diff_score = max(diff_score - margin, 0)"]
    ApplyMargin --> Final["final_score = (diff_score + curr_mean) / sqrt(node_leaves)"]
    Final --> Store["node.final_score = final_score"]
```

**Key Formula:**
- `local_score = curr_mean - parent_mean` (compare to siblings)
- `global_score = curr_mean - global_mean` (currently set to 0 in [search_r1/llm_agent/tree_node.py:211]())
- `diff_score = max(global_score + local_score - margin, 0)`
- `final_score = (diff_score + curr_mean) / sqrt(curr_leaf_num)`

**Sources:** [search_r1/llm_agent/tree_node.py:192-222]()

### Token-Level Score Generation

The `get_token_level_score_from_leaf` method ([search_r1/llm_agent/tree_node.py:224-259]()) converts node-level scores into token-level rewards for RL training:

#### Base Mode (Tree-GRPO)

In base mode ([search_r1/llm_agent/tree_node.py:255-257]()), the entire trajectory receives a single reward at the final token:

```python
# Tree-GRPO uses base mode
valid_response_length = self.tensor_fn.create_attention_mask(self.responses).sum()
final_token_level_scores[valid_response_length-1] = self.original_score
```

#### Tree-Diff Mode

In tree_diff mode ([search_r1/llm_agent/tree_node.py:231-253]()), rewards are distributed across tokens based on which ancestor node they came from:

```mermaid
flowchart LR
    Leaf["Leaf Node"] --> TraverseUp["Traverse up to root"]
    TraverseUp --> CollectScores["Collect final_score from each ancestor"]
    CollectScores --> CollectLengths["Collect response lengths"]
    CollectLengths --> Reverse["Reverse lists (root → leaf)"]
    Reverse --> Assign["Assign scores to token ranges"]
    
    subgraph "Token Assignment"
        Range1["tokens[l1:r1] = score1"]
        Range2["tokens[l2:r2] = score2"]
        Range3["tokens[l3:r3] = score3"]
    end
    
    Assign --> Range1
    Assign --> Range2
    Assign --> Range3
```

This creates step-level supervision where each reasoning step (from parent to child) receives its differential reward.

**Sources:** [search_r1/llm_agent/tree_node.py:224-259]()

---

## Memory Management

### Tree Deletion

The `delete_tree_from_root` method ([search_r1/llm_agent/tree_node.py:294-314]()) cleans up all nodes in the tree to free memory:

```python
def delete_tree_from_root(self):
    """
    Delete the tree from root
    """
    all_nodes_list = self.get_subtree_nodes()
    all_nodes_list.append(self)

    for node in all_nodes_list:
        # Clear all tensor references
        node.prompts = None
        node.input_ids = None
        node.attention_mask = None
        node.position_ids = None
        node.responses = None
        node.responses_with_info_mask = None

        # Clear tree structure
        node._child_node.clear()
        node.parent_node = None

        # Clear log probability lists
        node.log_prob_list.clear()
```

This is critical for managing memory during training, as trees can grow large and hold significant GPU tensor memory.

**Sources:** [search_r1/llm_agent/tree_node.py:294-314]()

---

## Debug Utilities

### Debug Mode

The module supports a debug mode controlled by the `TREE_SEARCH_DEBUG` environment variable ([search_r1/llm_agent/tree_node.py:14-18]()):

```python
DEBUG: bool = os.environ.get('TREE_SEARCH_DEBUG', '').lower() == 'true'

def dprint(*args, **kwargs):
    if DEBUG:
        print(*args, **kwargs)
```

Debug prints are scattered throughout methods like `sample_leaf`, `_prune_subtree`, and `check_all_nodes_child` to trace tree operations.

### Validation Methods

The `check_all_nodes_child` method ([search_r1/llm_agent/tree_node.py:285-292]()) validates that no node is its own child, detecting circular reference bugs:

```python
def check_all_nodes_child(self):
    for node in self.get_subtree_nodes():
        node_child_list = node.child_node
        node_child_node_uid_list = []
        for node_child_node in node_child_list:
            node_child_node_uid_list.append(node_child_node.node_uid)
        if node.node_uid in node_child_node_uid_list:
            dprint(f'error!! node.uid in node_child_node_uid_list!!! ...')
```

**Sources:** [search_r1/llm_agent/tree_node.py:14-18](), [search_r1/llm_agent/tree_node.py:285-292]()

---

## Summary Table: TreeNode Methods

| Method | Purpose | Complexity |
|--------|---------|------------|
| `add_child` | Add child node with validation | O(1) |
| `get_subtree_nodes` | BFS traversal of all descendants | O(n) |
| `get_subtree_leaves_num` | Count leaves in subtree | O(n) |
| `get_expand_node` | Select nodes for expansion | O(n) |
| `sample_leaf` | Sample and prune to k leaves | O(n) |
| `set_leaf_original_score` | Set leaf reward | O(1) |
| `dfs_subtree_leaf_score` | Aggregate leaf scores (static) | O(n) |
| `calculate_final_score_from_root` | Compute diff-based rewards | O(n²) |
| `get_token_level_score_from_leaf` | Convert to token-level scores | O(depth) |
| `_prune_subtree` | Remove unselected branches | O(n) |
| `delete_tree_from_root` | Free memory | O(n) |

**Sources:** [search_r1/llm_agent/tree_node.py:103-314]()

---

