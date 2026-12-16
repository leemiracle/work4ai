<!-- source: DeepWiki mcp.deepwiki.com · repo opendilab/LightZero · page 7 Glossary · fetched 2026-12-07 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [README.zh.md](README.zh.md)
- [assets/mcts_rl_evolution_overview.png](assets/mcts_rl_evolution_overview.png)
- [lzero/config/meta.py](lzero/config/meta.py)
- [lzero/entry/train_muzero.py](lzero/entry/train_muzero.py)
- [lzero/entry/utils.py](lzero/entry/utils.py)
- [lzero/mcts/buffer/game_buffer.py](lzero/mcts/buffer/game_buffer.py)
- [lzero/mcts/ctree/ctree_efficientzero/lib/cnode.cpp](lzero/mcts/ctree/ctree_efficientzero/lib/cnode.cpp)
- [lzero/mcts/ctree/ctree_gumbel_muzero/lib/cnode.cpp](lzero/mcts/ctree/ctree_gumbel_muzero/lib/cnode.cpp)
- [lzero/mcts/ctree/ctree_muzero/lib/cnode.cpp](lzero/mcts/ctree/ctree_muzero/lib/cnode.cpp)
- [lzero/mcts/ctree/ctree_sampled_efficientzero/lib/cnode.cpp](lzero/mcts/ctree/ctree_sampled_efficientzero/lib/cnode.cpp)
- [lzero/mcts/ctree/ctree_sampled_muzero/lib/cnode.cpp](lzero/mcts/ctree/ctree_sampled_muzero/lib/cnode.cpp)
- [lzero/mcts/ptree/ptree_ez.py](lzero/mcts/ptree/ptree_ez.py)
- [lzero/mcts/ptree/ptree_mz.py](lzero/mcts/ptree/ptree_mz.py)
- [lzero/mcts/ptree/ptree_sez.py](lzero/mcts/ptree/ptree_sez.py)
- [lzero/mcts/ptree/ptree_stochastic_mz.py](lzero/mcts/ptree/ptree_stochastic_mz.py)
- [lzero/mcts/tree_search/mcts_ctree.py](lzero/mcts/tree_search/mcts_ctree.py)
- [lzero/model/common.py](lzero/model/common.py)
- [lzero/model/sampled_muzero_model_mlp.py](lzero/model/sampled_muzero_model_mlp.py)
- [lzero/model/unizero_model.py](lzero/model/unizero_model.py)
- [lzero/model/unizero_world_models/tokenizer.py](lzero/model/unizero_world_models/tokenizer.py)
- [lzero/model/unizero_world_models/world_model.py](lzero/model/unizero_world_models/world_model.py)
- [lzero/policy/efficientzero.py](lzero/policy/efficientzero.py)
- [lzero/policy/muzero.py](lzero/policy/muzero.py)
- [lzero/policy/sampled_efficientzero.py](lzero/policy/sampled_efficientzero.py)
- [lzero/policy/unizero.py](lzero/policy/unizero.py)
- [lzero/worker/alphazero_collector.py](lzero/worker/alphazero_collector.py)
- [lzero/worker/alphazero_evaluator.py](lzero/worker/alphazero_evaluator.py)
- [lzero/worker/muzero_collector.py](lzero/worker/muzero_collector.py)
- [lzero/worker/muzero_evaluator.py](lzero/worker/muzero_evaluator.py)
- [setup.py](setup.py)
- [zoo/README.md](zoo/README.md)
- [zoo/box2d/lunarlander/config/lunarlander_cont_sampled_efficientzero_config.py](zoo/box2d/lunarlander/config/lunarlander_cont_sampled_efficientzero_config.py)

</details>



This page provides definitions for codebase-specific terms, domain concepts, and technical jargon used within the LightZero framework. It serves as a reference for onboarding engineers to understand the implementation details and theoretical foundations of the MCTS+RL algorithm family.

## Core Concepts & Terms

| Term | Definition | Code Reference |
| :--- | :--- | :--- |
| **ctree** | The C++ implementation of the MCTS tree structure, used for high-performance simulations. | [lzero/mcts/tree_search/mcts_ctree.py:1-10]() |
| **ptree** | The Python implementation of the MCTS tree structure, primarily used for debugging or smaller-scale tests. | [lzero/mcts/ptree/ptree_mz.py:1-15]() |
| **GameSegment** | A sequence of transitions (observations, actions, rewards) representing a portion of an episode, used as the unit of storage in replay buffers. | [lzero/mcts/buffer/game_segment.py:1-20]() |
| **Latent State** | The hidden representation of the environment state produced by the Representation Network. | [lzero/model/common.py:131-141]() |
| **Value Prefix** | The cumulative reward predicted by the model for a sequence of transitions, often used in EfficientZero to handle multi-step returns. | [lzero/model/common.py:118-129]() |
| **Categorical Distribution** | A method of representing continuous values (like reward or value) as a discrete probability distribution over a range of "supports". | [lzero/policy/muzero.py:48-50]() |
| **Symlog** | A symmetric logarithmic transformation used to compress the range of target values while preserving sign. | [lzero/entry/utils.py:95-108]() |
| **Reanalysis** | The process of re-computing MCTS search statistics (policy and value targets) using the latest network weights for older data in the buffer. | [lzero/mcts/buffer/game_buffer.py:32-38]() |

**Sources:**
- [lzero/mcts/buffer/game_segment.py]()
- [lzero/model/common.py]()
- [lzero/policy/muzero.py]()
- [lzero/entry/utils.py]()

---

## Technical Component Mapping

The following diagram maps high-level conceptual modules to their specific class implementations and file locations within the LightZero repository.

### Natural Language to Code Entity Space: Architecture
```mermaid
graph TD
    subgraph "Natural Language Concepts"
        A["Data Collection"]
        B["Policy Evaluation"]
        C["Neural Network Model"]
        D["Replay Buffer"]
    end

    subgraph "Code Entity Space"
        A --> E["MuZeroCollector"]
        B --> F["MuZeroEvaluator"]
        C --> G["MZNetworkOutput"]
        D --> H["GameBuffer"]
    end

    style E stroke-dasharray: 5 5
    style F stroke-dasharray: 5 5
    style G stroke-dasharray: 5 5
    style H stroke-dasharray: 5 5

    E_ref["lzero/worker/muzero_collector.py"] -.-> E
    F_ref["lzero/worker/muzero_evaluator.py"] -.-> F
    G_ref["lzero/model/common.py"] -.-> G
    H_ref["lzero/mcts/buffer/game_buffer.py"] -.-> H
```
**Sources:**
- [lzero/worker/muzero_collector.py:20-33]()
- [lzero/worker/muzero_evaluator.py:22-30]()
- [lzero/model/common.py:131-141]()
- [lzero/mcts/buffer/game_buffer.py:15-20]()

---

## MCTS Implementation Details

LightZero utilizes a dual-language approach for MCTS to balance developer flexibility and execution speed.

### Python vs C++ Tree Nodes
The system defines different node structures depending on whether it is using the Python `ptree` or the C++ `ctree` (compiled via Cython).

*   **Selection Logic**: Uses UCB (Upper Confidence Bound) to navigate the tree.
*   **Expansion**: Adding new leaf nodes based on policy logits.
*   **Backpropagation**: Updating the value and visit counts of parent nodes.

### Logic Flow: Search & Policy Interaction
```mermaid
sequenceDiagram
    participant P as MuZeroPolicy
    participant M as MCTSCtree
    participant N as CNode (C++)

    P->>M: search(state, policy_logits, value)
    M->>N: create_root()
    loop simulations
        M->>N: selection(UCB)
        M->>P: dynamics_forward(latent_state, action)
        P-->>M: next_latent_state, reward, policy, value
        M->>N: expansion_and_backpropagation()
    end
    M-->>P: root_values, visit_counts
```
**Sources:**
- [lzero/policy/muzero.py:14-15]()
- [lzero/mcts/tree_search/mcts_ctree.py:1-20]()
- [lzero/mcts/ctree/ctree_muzero/lib/cnode.cpp:1-50]()

---

## Domain Specific Vocabulary

### 1. Discrete Support
Used in `CategoricalDistribution` to map a scalar value $x$ to a discrete probability vector. This is implemented in `phi_transform` and `scalar_transform`.
*   **File Pointer**: [lzero/policy/muzero.py:48-62]()

### 2. World Model (UniZero)
A transformer-based architecture that replaces the standard MuZero dynamics. It consists of a `Tokenizer` and a `Transformer` backbone.
*   **File Pointer**: [lzero/policy/unizero.py:56-64]()

### 3. Priority Prob Alpha/Beta
Parameters for Prioritized Experience Replay (PER). `alpha` determines how much prioritization is used, and `beta` is for importance sampling correction.
*   **File Pointer**: [lzero/mcts/buffer/game_buffer.py:62-64]()

### 4. SimNorm (Simplicial Normalization)
A normalization technique that groups features and applies softmax, helping to stabilize the latent state representations in world models.
*   **File Pointer**: [lzero/model/common.py:145-180]()

### 5. LoRA (Low-Rank Adaptation)
Used in curriculum learning (specifically for UniZero/ReZero) to freeze the backbone and only train small adapter weights.
*   **File Pointer**: [lzero/entry/utils.py:130-188]()

---

## Configuration Jargon

| Key | Meaning | Context |
| :--- | :--- | :--- |
| `update_per_collect` | Number of gradient steps per collection cycle. | Training Loop |
| `num_unroll_steps` | Number of future steps the model predicts during training. | MuZero/EfficientZero |
| `td_steps` | Temporal Difference steps for value target calculation. | Learning |
| `mcts_ctree` | Boolean flag to toggle C++ tree search. | Policy Config |
| `sampled_algo` | Flag for algorithms that sample actions in MCTS (e.g., Sampled MuZero). | Collector |

**Sources:**
- [lzero/policy/muzero.py:126-140]()
- [lzero/policy/sampled_efficientzero.py:77-82]()
- [lzero/mcts/buffer/game_buffer.py:158-159]()