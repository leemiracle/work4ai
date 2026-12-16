<!-- source: DeepWiki mcp.deepwiki.com · repo AMAP-ML/Tree-GRPO · extra page Tree Search Manager · fetched 2026-12-07 -->

# Tree Search Manager

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [search_r1/llm_agent/generation_ts.py](search_r1/llm_agent/generation_ts.py)
- [search_r1/llm_agent/tree_node.py](search_r1/llm_agent/tree_node.py)

</details>



## Purpose and Scope

The Tree Search Manager (`LLMGenerationTreeSearchManager`) is the core orchestration component of the Tree-GRPO algorithm. It manages tree-based exploration of LLM action chains for reinforcement learning-based question answering tasks. Unlike the baseline GRPO which generates independent chains, this manager builds and expands search trees to efficiently explore the action space.

For information about the underlying tree data structure, see [Tree Node Structure](#3.1.2). For details on how rewards are computed and propagated through the tree, see [Reward Mechanisms](#3.1.3). For the baseline chain-based approach, see [Baseline GRPO Algorithm](#3.2).

**Sources:** [search_r1/llm_agent/generation_ts.py:1-50]()

---

## Configuration

The manager is configured via the `GenerationTreeSearchConfig` dataclass, which defines both generation constraints and tree search parameters.

### Configuration Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `max_turns` | int | - | Maximum number of action turns per chain |
| `max_start_length` | int | - | Maximum length of initial prompt |
| `max_prompt_length` | int | - | Maximum total prompt length including history |
| `max_response_length` | int | - | Maximum length of generated responses |
| `max_obs_length` | int | - | Maximum length of search observations |
| `num_gpus` | int | - | Number of GPUs for parallel generation |
| `no_think_rl` | bool | False | Whether to exclude thinking tokens from RL |
| `search_url` | str | None | URL for retrieval service endpoint |
| `topk` | int | 3 | Number of top search results to retrieve |
| `m` | int | 4 | Number of initial trees to construct |
| `n` | int | 2 | Number of nodes to expand per iteration |
| `l` | int | 1 | Number of expansion iterations |
| `k` | int | 4 | Number of final leaf samples per tree |
| `reward_mode` | str | 'tree_diff' | Reward computation mode ('base' or 'tree_diff') |
| `expand_mode` | str | 'random' | Node expansion selection strategy |

The tree search budget is determined by `m × (1 + n × l)` trees, which is significantly more efficient than the baseline GRPO's approach of generating `4m` independent chains.

**Sources:** [search_r1/llm_agent/generation_ts.py:19-36]()

---

## Core Components

### Class Architecture

```mermaid
graph TB
    Config["GenerationTreeSearchConfig<br/>(dataclass)"]
    Manager["LLMGenerationTreeSearchManager<br/>(class)"]
    Helper["TensorHelper<br/>(from tensor_helper.py)"]
    TreeNode["TreeNode<br/>(from tree_node.py)"]
    ActorWG["actor_rollout_wg<br/>(vLLM Worker Group)"]
    RewardFn["reward_fn<br/>(Reward Function)"]
    Tokenizer["tokenizer<br/>(HuggingFace Tokenizer)"]
    
    Config -->|"config parameter"| Manager
    Helper -->|"tensor_fn member"| Manager
    Manager -->|"creates and manages"| TreeNode
    ActorWG -->|"actor_rollout_wg member"| Manager
    RewardFn -->|"reward_fn member"| Manager
    Tokenizer -->|"tokenizer member"| Manager
    
    Manager -->|"calls generate_sequences()"| ActorWG
    Manager -->|"calls for final scoring"| RewardFn
    Manager -->|"batch_tokenize"| Tokenizer
```

### Manager Initialization

The manager is initialized with key dependencies:

- **tokenizer**: HuggingFace tokenizer for text/token conversion
- **actor_rollout_wg**: Worker group that wraps vLLM for efficient parallel generation
- **reward_fn**: Function to compute task-specific rewards from final outputs
- **config**: Configuration object defining search parameters
- **is_validation**: Flag indicating validation mode

The manager maintains a `root_list` that tracks the root nodes of all active search trees during generation.

**Sources:** [search_r1/llm_agent/generation_ts.py:37-60]()

---

## Tree Construction Workflow

The tree search process follows a three-phase workflow implemented in `run_llm_loop_tree_search()`:

```mermaid
flowchart TD
    Start["Input: gen_batch<br/>(BS prompts)"]
    
    Phase1["Phase 1: Initial Tree Construction"]
    CreateRoots["Create m root nodes per prompt<br/>(root_list)"]
    InitChains["Generate m initial action chains<br/>gen_action_chain()"]
    
    Phase2["Phase 2: Iterative Expansion"]
    IterStart["For iteration in range(l)"]
    SelectNodes["Select n nodes per tree<br/>root.get_expand_node(n)"]
    ExpandNodes["Expand selected nodes<br/>gen_action_chain()"]
    IterCheck{{"More iterations?"}}
    
    Phase3["Phase 3: Sampling and Scoring"]
    SampleLeaves["Sample k leaves per tree<br/>root.sample_leaf(k)"]
    CalcRewards["Calculate rewards<br/>reward_fn()"]
    PropagateScores["Propagate scores through tree<br/>calculate_final_score_from_root()"]
    TokenScores["Extract token-level scores<br/>get_token_level_score_from_leaf()"]
    
    Output["Output: DataProto with<br/>responses + token_level_scores"]
    
    Start --> Phase1
    Phase1 --> CreateRoots
    CreateRoots --> InitChains
    InitChains --> Phase2
    
    Phase2 --> IterStart
    IterStart --> SelectNodes
    SelectNodes --> ExpandNodes
    ExpandNodes --> IterCheck
    IterCheck -->|"Yes"| SelectNodes
    IterCheck -->|"No"| Phase3
    
    Phase3 --> SampleLeaves
    SampleLeaves --> CalcRewards
    CalcRewards --> PropagateScores
    PropagateScores --> TokenScores
    TokenScores --> Output
```

### Phase 1: Initial Tree Construction

For each prompt in the batch (size `BS`), the manager creates `m` root nodes, resulting in `BS × m` total trees. Each root is initialized with:

- Unique `tree_uid` and `node_uid`
- Original prompt tensors (`input_ids`, `attention_mask`, `position_ids`)
- Depth 0, marked as root and active

The manager then calls `gen_action_chain()` to generate the first action sequence from each root, creating the initial tree structure.

**Sources:** [search_r1/llm_agent/generation_ts.py:554-592]()

### Phase 2: Iterative Expansion

For `l` iterations, the manager:

1. Calls `get_expand_node(n, mode)` on each root to select `n` nodes for expansion
2. Prepares a batch of expansion nodes by padding their tensors to equal length
3. Calls `gen_action_chain()` on all selected nodes simultaneously

This creates `BS × m × n × l` additional tree branches beyond the initial trees.

**Sources:** [search_r1/llm_agent/generation_ts.py:594-619]()

### Phase 3: Sampling and Scoring

After expansion completes:

1. Each root samples `k` leaf nodes via `sample_leaf(k)`, pruning unselected branches
2. Final responses are extracted and formatted into a `DataProto` object
3. The reward function computes original scores for all `BS × m × k` leaves
4. Scores are propagated through the tree structure via `calculate_final_score_from_root()`
5. Token-level scores are extracted from each leaf's ancestry path
6. Trees are deleted to free memory

**Sources:** [search_r1/llm_agent/generation_ts.py:621-708]()

---

## Action Chain Generation

The `gen_action_chain()` method is the core generation primitive that extends action sequences from given nodes.

### Generation Loop Structure

```mermaid
flowchart LR
    Input["Input: gen_batch, node_list, turns_stats"]
    
    subgraph "Initialization"
        InitResp["Initialize responses from nodes<br/>(original_right_side)"]
        InitMask["active_mask = all True"]
    end
    
    subgraph "Main Loop (step in range(max_turns))"
        CheckTurns{{"turns_stats < max_turns?"}}
        GenStep["Generate responses<br/>actor_rollout_wg.generate_sequences()"]
        PostProc["Post-process responses<br/>_postprocess_responses()"]
        Execute["Execute actions<br/>execute_predictions()"]
        UpdateState["Update rolling state<br/>_update_rolling_state()"]
        CreateNode["Create TreeNode for each response"]
        UpdateMask["Update active_mask based on dones"]
    end
    
    subgraph "Final Generation"
        FinalGen["Final LLM rollout for active sequences"]
        FinalNode["Create final leaf nodes"]
    end
    
    Input --> InitResp
    InitResp --> InitMask
    InitMask --> CheckTurns
    CheckTurns -->|"Yes"| GenStep
    GenStep --> PostProc
    PostProc --> Execute
    Execute --> UpdateState
    UpdateState --> CreateNode
    CreateNode --> UpdateMask
    UpdateMask --> CheckTurns
    CheckTurns -->|"No"| FinalGen
    FinalGen --> FinalNode
```

### Key Generation Steps

1. **State Initialization**: Extract existing responses from parent nodes and initialize tensors ([generation_ts.py:296-326]())

2. **Turn-based Generation**: For each turn up to `max_turns`:
   - Filter active sequences based on `turns_stats` and `active_mask`
   - Call `_generate_with_gpu_padding()` to generate responses via vLLM
   - Extract log probabilities for potential future use
   - Post-process responses to extract `<search>` or `<answer>` actions
   - Execute actions and receive observations from search engine
   - Update rolling state by concatenating responses and observations
   - Create child `TreeNode` for each generated response
   - Update masks based on done signals

3. **Final Generation**: For remaining active sequences, generate one final response without performing search

Each generated node stores its full state (input_ids, responses, masks) and maintains parent-child relationships for later tree traversal.

**Sources:** [search_r1/llm_agent/generation_ts.py:279-553]()

---

## GPU Padding and Multi-GPU Support

### Multi-GPU Batch Padding

The `_generate_with_gpu_padding()` method ensures batch sizes are divisible by the number of GPUs:

```mermaid
flowchart TD
    Input["active_batch"]
    CheckGPU{{"num_gpus > 1?"}}
    CheckDiv{{"batch_size % num_gpus == 0?"}}
    
    NoPad["Return actor_rollout_wg.generate_sequences()"]
    
    CalcPad["padding_size = num_gpus - remainder"]
    CreatePad["Replicate first sequence<br/>to create padding"]
    Concat["Concatenate original + padding"]
    Generate["actor_rollout_wg.generate_sequences()"]
    Trim["Remove padding from output"]
    
    Output["Return trimmed output"]
    
    Input --> CheckGPU
    CheckGPU -->|"No"| NoPad
    CheckGPU -->|"Yes"| CheckDiv
    CheckDiv -->|"Yes"| NoPad
    CheckDiv -->|"No"| CalcPad
    CalcPad --> CreatePad
    CreatePad --> Concat
    Concat --> Generate
    Generate --> Trim
    Trim --> Output
```

This ensures efficient GPU utilization by padding the batch to the nearest multiple of `num_gpus` and removing padding sequences from the output.

**Sources:** [search_r1/llm_agent/generation_ts.py:222-271]()

---

## Response Processing

### Response Post-Processing

The `_postprocess_responses()` method extracts actions from LLM outputs:

1. Decode response tokens to strings
2. Truncate at the first `</search>` or `</answer>` tag
3. Re-tokenize the truncated strings

This ensures responses are properly formatted for action extraction and prevents the model from generating beyond action boundaries.

**Sources:** [search_r1/llm_agent/generation_ts.py:70-92]()

### Action Extraction

The `postprocess_predictions()` method parses text to identify actions:

```python
pattern = r'<(search|answer)>(.*?)</\1>'
```

- **search action**: Extract query between `<search>` and `</search>` tags
- **answer action**: Extract answer between `<answer>` and `</answer>` tags
- **invalid action**: No matching pattern found

**Sources:** [search_r1/llm_agent/generation_ts.py:800-829]()

---

## Environment Interaction

### Search Execution

The manager interacts with retrieval services through the `execute_predictions()` method:

| Action Type | Behavior | Observation | Done Signal |
|-------------|----------|-------------|-------------|
| `search` | Execute batch search via `batch_search()` | `<information>search_results</information>` | False |
| `answer` | Terminal action | Empty string | True |
| invalid | Provide error feedback | Error message prompting retry | False |

### Batch Search Flow

```mermaid
sequenceDiagram
    participant Manager as LLMGenerationTreeSearchManager
    participant BatchSearch as batch_search()
    participant HTTP as HTTP POST
    participant Server as Retrieval Server
    participant Format as _passages2string()
    
    Manager->>Manager: postprocess_predictions()<br/>Extract search queries
    Manager->>BatchSearch: queries list
    BatchSearch->>HTTP: POST to search_url<br/>payload: {queries, topk}
    HTTP->>Server: HTTP Request
    Server-->>HTTP: JSON response
    HTTP-->>BatchSearch: {'result': [...]}
    BatchSearch->>Format: For each result
    Format-->>BatchSearch: Formatted string
    BatchSearch-->>Manager: List of search results
    Manager->>Manager: Wrap in <information> tags
```

The search results are formatted with document titles and content, then inserted into the LLM's observation stream.

**Sources:** [search_r1/llm_agent/generation_ts.py:742-868]()

---

## State Management

### Rolling State Updates

The manager maintains two parallel state representations:

1. **Rolling State** (`rollings`): Left-side input for next generation
   - Updated via `_update_rolling_state()`
   - Concatenates: `input_ids + responses + observations`
   - Truncates to `max_prompt_length` from the right

2. **Right-Side State** (`original_right_side`): Response accumulation
   - Updated via `_update_right_side()`
   - Stores: `responses`, `responses_with_info_mask`, `turns_mask`
   - Information blocks are masked for gradient computation

### Tensor Helpers

The manager uses `TensorHelper` for common operations:

- `concatenate_with_padding()`: Join tensors with proper padding
- `create_attention_mask()`: Generate attention masks from input_ids
- `create_position_ids()`: Generate position IDs from attention masks
- `pad_and_stack()`: Stack variable-length tensors with padding
- `cut_to_effective_len()`: Trim tensors to actual content length

**Sources:** [search_r1/llm_agent/generation_ts.py:110-217]()

---

## Integration Points

### Upstream Dependencies

```mermaid
graph TB
    Trainer["RayPPOTrainer<br/>(training orchestration)"]
    Config["Hydra Config<br/>(YAML configuration)"]
    
    Manager["LLMGenerationTreeSearchManager"]
    
    ActorWG["actor_rollout_wg<br/>(vLLM Worker Group)"]
    RewardFn["reward_fn<br/>(RewardManager)"]
    Tokenizer["tokenizer<br/>(HuggingFace)"]
    SearchServer["Retrieval Server<br/>(HTTP endpoint)"]
    
    Trainer -->|"instantiates"| Manager
    Config -->|"provides GenerationTreeSearchConfig"| Manager
    
    Manager -->|"calls generate_sequences()"| ActorWG
    Manager -->|"calls for scoring"| RewardFn
    Manager -->|"batch_tokenize"| Tokenizer
    Manager -->|"HTTP POST /retrieve"| SearchServer
```

**Sources:** [search_r1/llm_agent/generation_ts.py:37-58]()

### Output Format

The manager returns a `DataProto` object with:

**Tensor Batch Keys:**
- `prompts`: Original prompt input_ids
- `responses`: Generated response tokens (right-side)
- `input_ids`: Concatenated prompts + responses
- `attention_mask`: Full sequence attention mask
- `info_mask`: Mask for information blocks (for gradient masking)
- `position_ids`: Position IDs for the full sequence
- `turns_mask`: Per-token turn indicators
- `token_level_scores`: Reward scores per token

**Non-Tensor Batch Keys:**
- `uid`: Unique identifiers for examples
- `data_source`: Dataset source (e.g., 'hotpotqa')
- `reward_model`: Ground truth information
- `tree_uid`: Tree identifier for grouping samples

**Meta Info:**
- `turns_stats`: Number of action turns per example
- `active_mask`: Whether final state was active
- `valid_action_stats`: Count of valid actions taken
- `valid_search_stats`: Count of search actions taken

This structured output is consumed by the GRPO training algorithm for policy optimization.

**Sources:** [search_r1/llm_agent/generation_ts.py:621-708]()

---

## Computational Efficiency

The tree-based approach achieves significant computational savings compared to baseline GRPO:

| Approach | Trees Generated | Computational Cost |
|----------|----------------|-------------------|
| Baseline GRPO | `4m` independent chains | 4× |
| Tree-GRPO | `m + (m × n × l)` shared exploration | 1× (with typical params) |

With default parameters (`m=4, n=2, l=1`), Tree-GRPO generates:
- Initial: 4 trees
- Expansion: 4 × 2 × 1 = 8 additional branches
- Total equivalent exploration with shared computation across branches

The tree structure enables:
- **Shared computation** across branches with common prefixes
- **Efficient exploration** by expanding promising nodes
- **Better supervision** through differential reward signals

**Sources:** Diagram 3 from high-level architecture

---

