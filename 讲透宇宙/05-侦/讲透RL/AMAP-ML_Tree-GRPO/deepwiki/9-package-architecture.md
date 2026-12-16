<!-- source: DeepWiki mcp.deepwiki.com · repo AMAP-ML/Tree-GRPO · page 9 Package Architecture · fetched 2026-12-07 -->

# Package Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [search_r1/__init__.py](search_r1/__init__.py)
- [search_r1/llm_agent/__init__.py](search_r1/llm_agent/__init__.py)
- [search_r1/llm_agent/generation.py](search_r1/llm_agent/generation.py)
- [search_r1/llm_agent/generation_ts.py](search_r1/llm_agent/generation_ts.py)

</details>



This page documents the organization of the `search_r1` Python package, including its module structure, core components, and how different subsystems are organized within the package hierarchy. This focuses on the physical code organization rather than algorithmic details.

For information about the Tree-GRPO and GRPO algorithms themselves, see [Core Algorithms](#3). For data processing workflows, see [Data Processing](#4). For retrieval service implementations, see [Retrieval Services](#5).

---

## Package Overview

The `search_r1` package is the main Python namespace containing all core RL training components, LLM agent logic, and supporting utilities for the Tree-GRPO system. The package is organized into several functional subpackages and modules.

### Top-Level Structure

```mermaid
graph TB
    search_r1["search_r1/"]
    
    llm_agent["llm_agent/"]
    data["data_processing/"]
    retrieval["retrieval_services/"]
    
    search_r1 --> llm_agent
    search_r1 --> data
    search_r1 --> retrieval
    
    gen["generation.py<br/>LLMGenerationManager"]
    gen_ts["generation_ts.py<br/>LLMGenerationTreeSearchManager"]
    tensor["tensor_helper.py<br/>TensorHelper"]
    tree["tree_node.py<br/>TreeNode"]
    
    llm_agent --> gen
    llm_agent --> gen_ts
    llm_agent --> tensor
    llm_agent --> tree
    
    qa_merge["qa_search_train_merge.py<br/>qa_search_test_merge.py"]
    download["download.py"]
    
    data --> qa_merge
    data --> download
    
    local_search["local_search_server.py<br/>FastAPI + E5 + FAISS"]
    bing_search["bing_search_server.py<br/>FastAPI + Brightdata"]
    cache["cache.py<br/>FileCache/RedisCache"]
    
    retrieval --> local_search
    retrieval --> bing_search
    retrieval --> cache
```

**Sources:** [search_r1/__init__.py:1-1](), [search_r1/llm_agent/__init__.py:1-1](), [search_r1/llm_agent/generation.py:1-13](), [search_r1/llm_agent/generation_ts.py:1-16]()

---

## Core Module: `llm_agent`

The `llm_agent` subpackage contains the primary RL training components that implement both baseline GRPO and Tree-GRPO algorithms. This module bridges the veRL framework with custom tree-search logic.

### Component Hierarchy

```mermaid
graph LR
    subgraph "search_r1.llm_agent"
        LLMGenerationManager["LLMGenerationManager<br/>(generation.py)"]
        LLMGenerationTreeSearchManager["LLMGenerationTreeSearchManager<br/>(generation_ts.py)"]
        TensorHelper["TensorHelper<br/>(tensor_helper.py)"]
        TreeNode["TreeNode<br/>(tree_node.py)"]
        GenerationConfig["GenerationConfig<br/>(generation.py:15-25)"]
        GenerationTreeSearchConfig["GenerationTreeSearchConfig<br/>(generation_ts.py:19-35)"]
    end
    
    subgraph "External Dependencies"
        verl_DataProto["verl.DataProto"]
        actor_rollout_wg["actor_rollout_wg<br/>(vLLM inference)"]
        tokenizer["tokenizer<br/>(HuggingFace)"]
    end
    
    LLMGenerationManager --> TensorHelper
    LLMGenerationManager --> GenerationConfig
    LLMGenerationManager --> actor_rollout_wg
    LLMGenerationManager --> tokenizer
    LLMGenerationManager --> verl_DataProto
    
    LLMGenerationTreeSearchManager --> TensorHelper
    LLMGenerationTreeSearchManager --> TreeNode
    LLMGenerationTreeSearchManager --> GenerationTreeSearchConfig
    LLMGenerationTreeSearchManager --> actor_rollout_wg
    LLMGenerationTreeSearchManager --> tokenizer
    LLMGenerationTreeSearchManager --> verl_DataProto
```

**Sources:** [search_r1/llm_agent/generation.py:1-491](), [search_r1/llm_agent/generation_ts.py:1-869]()

### Key Classes and Their Roles

| Class | File | Purpose | Key Methods |
|-------|------|---------|-------------|
| `LLMGenerationManager` | generation.py:27-491 | Chain-based GRPO rollout manager | `run_llm_loop()`, `execute_predictions()`, `batch_search()` |
| `LLMGenerationTreeSearchManager` | generation_ts.py:37-869 | Tree-search based Tree-GRPO rollout manager | `run_llm_loop_tree_search()`, `gen_action_chain()` |
| `GenerationConfig` | generation.py:15-25 | Configuration for chain-based generation | Dataclass with max_turns, max_prompt_length, etc. |
| `GenerationTreeSearchConfig` | generation_ts.py:19-35 | Configuration for tree-search generation | Extends GenerationConfig with m, n, l, k parameters |
| `TensorHelper` | tensor_helper.py | Tensor manipulation utilities | `concatenate_with_padding()`, `create_attention_mask()` |
| `TreeNode` | tree_node.py | Tree structure for Tree-GRPO | `add_child()`, `sample_leaf()`, `calculate_final_score_from_root()` |

**Sources:** [search_r1/llm_agent/generation.py:15-491](), [search_r1/llm_agent/generation_ts.py:19-869]()

---

## Generation Managers: Detailed Architecture

The two generation managers implement different rollout strategies but share common infrastructure.

### Shared Components and Differences

```mermaid
graph TB
    subgraph "Shared Infrastructure"
        TensorHelper_shared["TensorHelper<br/>tensor manipulation"]
        tokenizer_shared["tokenizer<br/>text ↔ tokens"]
        actor_rollout_shared["actor_rollout_wg<br/>vLLM inference"]
        search_api["search API<br/>HTTP requests"]
    end
    
    subgraph "LLMGenerationManager (Baseline)"
        config_grpo["GenerationConfig<br/>max_turns, max_prompt_length"]
        run_llm_loop["run_llm_loop()<br/>lines 225-334"]
        update_rolling["_update_rolling_state()<br/>lines 95-120"]
        postprocess["_postprocess_responses()<br/>lines 56-77"]
        execute["execute_predictions()<br/>lines 368-420"]
    end
    
    subgraph "LLMGenerationTreeSearchManager (Tree-GRPO)"
        config_ts["GenerationTreeSearchConfig<br/>m, n, l, k params"]
        run_tree_search["run_llm_loop_tree_search()<br/>lines 554-708"]
        gen_action_chain["gen_action_chain()<br/>lines 279-553"]
        TreeNode_component["TreeNode<br/>tree structure"]
        reward_fn["reward_fn<br/>score calculation"]
    end
    
    TensorHelper_shared --> run_llm_loop
    TensorHelper_shared --> run_tree_search
    tokenizer_shared --> run_llm_loop
    tokenizer_shared --> run_tree_search
    actor_rollout_shared --> run_llm_loop
    actor_rollout_shared --> run_tree_search
    search_api --> execute
    search_api --> run_tree_search
    
    config_grpo --> run_llm_loop
    run_llm_loop --> update_rolling
    run_llm_loop --> postprocess
    run_llm_loop --> execute
    
    config_ts --> run_tree_search
    run_tree_search --> gen_action_chain
    gen_action_chain --> TreeNode_component
    run_tree_search --> reward_fn
```

**Sources:** [search_r1/llm_agent/generation.py:27-491](), [search_r1/llm_agent/generation_ts.py:37-869]()

### Method Mapping: LLMGenerationManager

| Method Name | Lines | Purpose | Returns |
|-------------|-------|---------|---------|
| `__init__()` | 28-45 | Initialize manager with tokenizer, actor, and config | None |
| `run_llm_loop()` | 225-334 | Main generation loop for chain-based rollout | DataProto with responses |
| `_batch_tokenize()` | 47-54 | Tokenize list of strings | torch.Tensor |
| `_postprocess_responses()` | 56-77 | Stop at `</search>` or `</answer>` tags | Tuple[torch.Tensor, List[str]] |
| `_process_next_obs()` | 79-93 | Tokenize and truncate observations | torch.Tensor |
| `_update_rolling_state()` | 95-120 | Concatenate prompt + response + obs | DataProto |
| `_update_right_side()` | 147-169 | Update response state with info mask | Dict |
| `_generate_with_gpu_padding()` | 174-223 | Handle multi-GPU padding requirements | DataProto |
| `execute_predictions()` | 368-420 | Execute search/answer actions | Tuple[List, List, List, List] |
| `postprocess_predictions()` | 422-451 | Parse `<search>` and `<answer>` tags | Tuple[List, List] |
| `batch_search()` | 453-463 | Batch search API calls | List[str] |

**Sources:** [search_r1/llm_agent/generation.py:27-491]()

### Method Mapping: LLMGenerationTreeSearchManager

| Method Name | Lines | Purpose | Returns |
|-------------|-------|---------|---------|
| `__init__()` | 38-59 | Initialize with reward_fn in addition to base params | None |
| `run_llm_loop_tree_search()` | 554-708 | Main tree-search loop with m trees, l iterations | DataProto with token_level_scores |
| `gen_action_chain()` | 279-553 | Generate action chain from node_list | None (updates TreeNodes) |
| `_get_action_log_probs()` | 273-277 | Average log probabilities across tokens | torch.Tensor |
| `_update_right_side()` | 177-216 | Update response with turns_mask tracking | Dict with turns_mask |
| `_info_masked_concatenate_with_padding()` | 140-174 | Concatenate with info mask and turns mask | Tuple[torch.Tensor, torch.Tensor, torch.Tensor] |

**Sources:** [search_r1/llm_agent/generation_ts.py:37-869]()

---

## Configuration Dataclasses

Both generation managers use dataclass-based configuration objects to manage hyperparameters.

### Configuration Parameters

```mermaid
graph LR
    subgraph "GenerationConfig"
        max_turns_g["max_turns: int<br/>Max action steps"]
        max_start_length_g["max_start_length: int<br/>Initial prompt length"]
        max_prompt_length_g["max_prompt_length: int<br/>Total context limit"]
        max_response_length_g["max_response_length: int<br/>LLM generation limit"]
        max_obs_length_g["max_obs_length: int<br/>Search result limit"]
        num_gpus_g["num_gpus: int<br/>GPU count for padding"]
        search_url_g["search_url: str<br/>Search API endpoint"]
        topk_g["topk: int<br/>Top-k search results"]
    end
    
    subgraph "GenerationTreeSearchConfig (extends GenerationConfig)"
        m["m: int<br/>Number of initial trees"]
        n["n: int<br/>Nodes to expand per iteration"]
        l["l: int<br/>Number of expansion iterations"]
        k["k: int<br/>Final samples per tree"]
        reward_mode["reward_mode: str<br/>'tree_diff' or 'base'"]
        expand_mode["expand_mode: str<br/>'random' or other"]
    end
    
    GenerationConfig --> GenerationTreeSearchConfig
```

**Sources:** [search_r1/llm_agent/generation.py:15-25](), [search_r1/llm_agent/generation_ts.py:19-35]()

### Configuration Usage Example

The configuration objects are instantiated and passed to generation managers:

| Parameter | Baseline GRPO | Tree-GRPO | Purpose |
|-----------|---------------|-----------|---------|
| `max_turns` | 4 | 3 | Maximum ReAct action steps |
| `max_prompt_length` | 4096 | 4096 | Context window limit |
| `num_gpus` | 2-8 | 2-8 | GPU count for batch padding |
| `search_url` | http://127.0.0.1:8000/retrieve | http://127.0.0.1:8000/retrieve | Retrieval API endpoint |
| `topk` | 3 | 3 | Number of search results |
| `m` | N/A | 2-4 | Initial tree count |
| `n` | N/A | 2 | Expansion nodes per iteration |
| `l` | N/A | 1 | Expansion iterations |
| `k` | N/A | 3-4 | Samples per tree |

**Sources:** [search_r1/llm_agent/generation.py:558-568](), [search_r1/llm_agent/generation_ts.py:936-952]()

---

## Data Flow: Generation Managers

The following diagram shows how data flows through the generation managers during rollout.

### LLMGenerationManager Data Flow

```mermaid
sequenceDiagram
    participant Trainer as "veRL Trainer"
    participant Manager as "LLMGenerationManager"
    participant TensorHelper as "TensorHelper"
    participant ActorRollout as "actor_rollout_wg"
    participant SearchAPI as "Search API"
    
    Trainer->>Manager: gen_batch (DataProto)
    Manager->>Manager: initialize rollings, active_mask
    
    loop max_turns iterations
        Manager->>TensorHelper: cut_to_effective_len(rollings)
        TensorHelper-->>Manager: trimmed rollings
        
        Manager->>ActorRollout: generate_sequences(rollings)
        ActorRollout-->>Manager: gen_output with responses
        
        Manager->>Manager: _postprocess_responses()
        Manager->>Manager: execute_predictions()
        Manager->>SearchAPI: batch_search(queries)
        SearchAPI-->>Manager: search_results
        
        Manager->>TensorHelper: concatenate_with_padding()
        TensorHelper-->>Manager: new_input_ids
        
        Manager->>Manager: update active_mask
    end
    
    Manager->>Manager: _compose_final_output()
    Manager-->>Trainer: final_output (DataProto)
```

**Sources:** [search_r1/llm_agent/generation.py:225-366]()

### LLMGenerationTreeSearchManager Data Flow

```mermaid
sequenceDiagram
    participant Trainer as "veRL Trainer"
    participant Manager as "LLMGenerationTreeSearchManager"
    participant TreeNode as "TreeNode instances"
    participant ActorRollout as "actor_rollout_wg"
    participant RewardFn as "reward_fn"
    
    Trainer->>Manager: gen_batch (DataProto)
    Manager->>Manager: create m root TreeNodes
    Manager->>Manager: gen_action_chain(root_list)
    
    loop l expansion iterations
        Manager->>TreeNode: get_expand_node(n)
        TreeNode-->>Manager: expansion_node_list
        
        Manager->>Manager: prepare expand_gen_batch
        Manager->>Manager: gen_action_chain(expansion_node_list)
        
        loop Action chain generation
            Manager->>ActorRollout: generate_sequences()
            ActorRollout-->>Manager: responses with log_probs
            Manager->>Manager: execute_predictions()
            Manager->>TreeNode: create child nodes
        end
    end
    
    Manager->>TreeNode: sample_leaf(k) for each tree
    TreeNode-->>Manager: final_node_list
    
    Manager->>RewardFn: compute rewards
    RewardFn-->>Manager: original_scores
    
    Manager->>TreeNode: set_leaf_original_score()
    Manager->>TreeNode: calculate_final_score_from_root()
    Manager->>TreeNode: get_token_level_score_from_leaf()
    
    Manager->>Manager: compose final_output
    Manager-->>Trainer: final_output with token_level_scores
```

**Sources:** [search_r1/llm_agent/generation_ts.py:554-708]()

---

## Helper Modules

The `llm_agent` subpackage includes two critical helper modules that are shared by both generation managers.

### TensorHelper

The `TensorHelper` class provides tensor manipulation utilities for handling variable-length sequences, padding, and masking operations.

**Key Responsibilities:**
- Concatenate tensors with padding alignment
- Create attention masks from input_ids
- Generate position_ids from attention masks
- Truncate sequences to effective length
- Handle left-padding vs right-padding

**Common Methods (Inferred from Usage):**
- `concatenate_with_padding(tensors: List[torch.Tensor]) -> torch.Tensor` - lines 99-103, 114-118
- `create_attention_mask(input_ids: torch.Tensor) -> torch.Tensor` - lines 106, 121
- `create_position_ids(attention_mask: torch.Tensor) -> torch.Tensor` - lines 107, 122
- `cut_to_effective_len(batch: Dict, keys: List[str]) -> Dict` - lines 243-246
- `pad_and_stack(tensors: List[torch.Tensor], pad_to_left: bool) -> torch.Tensor` - lines 313-315
- `_example_level_pad(tensor, strings, mask) -> Tuple` - lines 256, 302

**Sources:** [search_r1/llm_agent/generation.py:40-45](), [search_r1/llm_agent/generation_ts.py:52-57]()

### TreeNode

The `TreeNode` class implements the tree data structure for Tree-GRPO's hierarchical exploration strategy.

**Key Responsibilities:**
- Maintain parent-child relationships
- Store rollout state (input_ids, responses, masks)
- Track search tree metadata (depth, is_leaf, is_active)
- Implement tree traversal (DFS, leaf sampling)
- Calculate differential rewards across subtrees

**Core Attributes (Inferred from Usage):**
- `tree_uid: str` - Unique identifier for tree
- `node_uid: str` - Unique identifier for node
- `prompts: torch.Tensor` - Initial prompt
- `input_ids: torch.Tensor` - Full sequence
- `responses: torch.Tensor` - Response tokens
- `responses_with_info_mask: torch.Tensor` - Response with info masked
- `turns_mask: torch.Tensor` - Turn-level masking
- `parent_node: TreeNode` - Parent reference
- `children: List[TreeNode]` - Child nodes
- `is_root: bool` - Root node flag
- `is_leaf: bool` - Leaf node flag
- `depth: int` - Distance from root
- `reward_mode: str` - Reward calculation mode

**Core Methods (Inferred from Usage):**
- `add_child(child: TreeNode)` - line 447, 546
- `get_expand_node(n: int, mode: str) -> List[TreeNode]` - line 600
- `sample_leaf(k: int) -> List[TreeNode]` - line 632
- `set_leaf_original_score(score: float)` - line 670
- `calculate_final_score_from_root()` - line 674
- `get_token_level_score_from_leaf() -> torch.Tensor` - line 678
- `check_all_nodes_child()` - line 630
- `delete_tree_from_root()` - line 705

**Sources:** [search_r1/llm_agent/generation_ts.py:426-547](), [search_r1/llm_agent/generation.py:13]()

---

## Integration Points

The generation managers integrate with external components through well-defined interfaces.

### External Dependencies

```mermaid
graph TB
    subgraph "search_r1.llm_agent"
        LLMGen["LLMGenerationManager<br/>LLMGenerationTreeSearchManager"]
    end
    
    subgraph "veRL Framework"
        DataProto["DataProto<br/>Data container"]
        ActorRollout["actor_rollout_wg<br/>vLLM worker group"]
        Trainer["RayPPOTrainer<br/>RL training loop"]
    end
    
    subgraph "HuggingFace"
        Tokenizer["tokenizer<br/>AutoTokenizer"]
    end
    
    subgraph "Retrieval Services"
        SearchAPI["HTTP API<br/>POST /retrieve"]
    end
    
    subgraph "Reward Functions"
        RewardManager["RewardManager<br/>Score computation"]
    end
    
    Trainer -->|"gen_batch"| LLMGen
    LLMGen -->|"final_output"| Trainer
    
    LLMGen -->|"generate_sequences()"| ActorRollout
    ActorRollout -->|"responses, log_probs"| LLMGen
    
    LLMGen -->|"tokenize()"| Tokenizer
    Tokenizer -->|"input_ids"| LLMGen
    
    LLMGen -->|"POST queries"| SearchAPI
    SearchAPI -->|"search_results"| LLMGen
    
    LLMGen -->|"final_output"| RewardManager
    RewardManager -->|"scores"| LLMGen
```

**Sources:** [search_r1/llm_agent/generation.py:1-491](), [search_r1/llm_agent/generation_ts.py:1-869]()

### DataProto Interface

The `verl.DataProto` class is the primary data container used throughout the system. Generation managers consume and produce DataProto objects.

**DataProto Structure:**
```python
# Input to generation managers
gen_batch = DataProto.from_dict(
    tensors={
        'prompts': torch.Tensor,          # Initial prompts
        'input_ids': torch.Tensor,        # Tokenized prompts
        'attention_mask': torch.Tensor,   # Attention mask
        'position_ids': torch.Tensor,     # Position IDs
    },
    non_tensors={
        'uid': np.array,                  # Example IDs
        'data_source': np.array,          # Dataset source
        'reward_model': np.array,         # Ground truth data
    }
)

# Output from generation managers
final_output = DataProto(
    batch={
        'prompts': torch.Tensor,
        'responses': torch.Tensor,        # Generated responses
        'input_ids': torch.Tensor,        # Full sequences
        'attention_mask': torch.Tensor,
        'info_mask': torch.Tensor,        # Information masking
        'position_ids': torch.Tensor,
        'token_level_scores': torch.Tensor,  # Tree-GRPO only
        'turns_mask': torch.Tensor,       # Tree-GRPO only
    },
    non_tensor_batch={
        'uid': np.array,
        'data_source': np.array,
        'reward_model': np.array,
        'tree_uid': np.array,             # Tree-GRPO only
    },
    meta_info={
        'turns_stats': List[int],         # Action counts
        'active_mask': List[bool],        # Active flags
        'valid_action_stats': List[int],  # Valid actions
        'valid_search_stats': List[int],  # Search actions
    }
)
```

**Sources:** [search_r1/llm_agent/generation.py:225-366](), [search_r1/llm_agent/generation_ts.py:554-708]()

---

## Package Organization Summary

### File-to-Component Mapping

| File Path | Primary Classes | Lines | Purpose |
|-----------|----------------|-------|---------|
| `search_r1/__init__.py` | - | 1 | Package marker |
| `search_r1/llm_agent/__init__.py` | - | 1 | Subpackage marker |
| `search_r1/llm_agent/generation.py` | `LLMGenerationManager`, `GenerationConfig` | 491 | Chain-based GRPO rollout |
| `search_r1/llm_agent/generation_ts.py` | `LLMGenerationTreeSearchManager`, `GenerationTreeSearchConfig` | 1024 | Tree-search based Tree-GRPO rollout |
| `search_r1/llm_agent/tensor_helper.py` | `TensorHelper`, `TensorConfig` | Unknown | Tensor manipulation utilities |
| `search_r1/llm_agent/tree_node.py` | `TreeNode` | Unknown | Tree data structure |

### Import Dependencies

The package maintains clear separation of concerns through its import structure:

```python
# generation.py imports
from .tensor_helper import TensorHelper, TensorConfig
from .tree_node import TreeNode, DEBUG, dprint
from verl import DataProto
from verl.utils.tracking import Tracking

# generation_ts.py imports  
from .tensor_helper import TensorHelper, TensorConfig
from .tree_node import TreeNode, DEBUG, dprint
from verl import DataProto
from verl.utils.tracking import Tracking
```

**Sources:** [search_r1/llm_agent/generation.py:1-13](), [search_r1/llm_agent/generation_ts.py:1-16]()

---

## Usage Patterns

The generation managers are typically instantiated and used within the veRL training framework as follows:

### Baseline GRPO Usage

```python
# Initialization (generation.py:558-573)
gen_config = GenerationConfig(
    max_turns=4,
    max_start_length=2048,
    max_prompt_length=4096,
    max_response_length=500,
    max_obs_length=500,
    num_gpus=2,
    search_url="http://127.0.0.1:8000/retrieve",
    topk=3,
)
generation_manager = LLMGenerationManager(
    tokenizer=tokenizer,
    actor_rollout_wg=actor_rollout_wg,
    config=gen_config
)

# Execution (generation.py:633)
final_output = generation_manager.run_llm_loop(gen_batch, initial_input_ids)
```

### Tree-GRPO Usage

```python
# Initialization (generation_ts.py:936-958)
gen_config = GenerationTreeSearchConfig(
    max_turns=3,
    max_start_length=2048,
    max_prompt_length=4096,
    max_response_length=500,
    max_obs_length=500,
    num_gpus=2,
    search_url="http://127.0.0.1:8000/retrieve",
    topk=3,
    m=2,  # Number of trees
    n=2,  # Expansion nodes
    l=1,  # Expansion iterations
    k=3,  # Samples per tree
    reward_mode='tree_diff',
    expand_mode='random',
)
generation_manager = LLMGenerationTreeSearchManager(
    tokenizer=tokenizer,
    actor_rollout_wg=actor_rollout_wg,
    reward_fn=reward_fn,
    config=gen_config
)

# Execution (generation_ts.py:1018)
final_output = generation_manager.run_llm_loop_tree_search(gen_batch, initial_input_ids)
```

**Sources:** [search_r1/llm_agent/generation.py:558-633](), [search_r1/llm_agent/generation_ts.py:936-1018]()