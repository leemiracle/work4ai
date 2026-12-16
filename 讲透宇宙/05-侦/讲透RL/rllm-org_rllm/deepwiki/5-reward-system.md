<!-- source: DeepWiki mcp.deepwiki.com · repo rllm-org/rllm · page 5 Reward System · fetched 2026-11-13 -->

# Reward System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rllm/data/dataset_types.py](rllm/data/dataset_types.py)
- [rllm/rewards/__init__.py](rllm/rewards/__init__.py)
- [rllm/rewards/code_reward.py](rllm/rewards/code_reward.py)
- [rllm/rewards/math_reward.py](rllm/rewards/math_reward.py)
- [rllm/rewards/reward_types.py](rllm/rewards/reward_types.py)
- [scripts/data/code_dataset.py](scripts/data/code_dataset.py)

</details>



The reward system evaluates agent responses and assigns numerical rewards based on correctness across different problem domains. It provides the feedback signal for reinforcement learning training by determining which agent actions should be reinforced. The system supports evaluation for mathematical reasoning (page 5.3), code generation (page 5.2), and web-based tasks.

The reward system integrates with the training backends through the `RewardFunction` protocol (page 5.1) and uses domain-specific evaluation utilities. Dataset preparation is handled by preprocessing scripts that standardize problem formats and embed reward metadata (page 6.1).

## System Architecture

The reward system is organized around domain-specific reward functions that implement the `RewardFunction` protocol, consuming `task_info` dictionaries and agent responses to produce `RewardOutput` objects with reward values and metadata.

### Reward System Component Map

```mermaid
graph TB
    subgraph "Core Data Types [rllm/rewards/reward_types.py]"
        RewardConfig["RewardConfig<br/>correct_reward: 1.0<br/>incorrect_reward: 0.0<br/>format_error_reward: 0.0<br/>toolcall_bonus: 0.5"]
        RewardType["RewardType enum<br/>MATH | CODE | WEB | UNK"]
        RewardInput["RewardInput<br/>task_info: dict<br/>action: str"]
        RewardOutput["RewardOutput<br/>reward: float<br/>is_correct: bool<br/>metadata: dict"]
    end
    
    subgraph "Entry Points [rllm/rewards/__init__.py]"
        rllm_reward_fn_math["rllm_reward_fn_math()"]
        rllm_reward_fn_code["rllm_reward_fn_code()"]
    end
    
    subgraph "Domain Implementations"
        RewardMathFn["RewardMathFn<br/>[rllm/rewards/math_reward.py:18-95]"]
        RewardCodeFn["RewardCodeFn<br/>[rllm/rewards/code_reward.py:397-471]"]
    end
    
    subgraph "Evaluation Utilities"
        extract_answer["extract_answer()<br/>grade_answer_mathd()<br/>grade_answer_sympy()"]
        taco_run_test["taco_run_test()<br/>lcb_check_correctness_v2()<br/>leetcode_check_correctness()"]
        firejail["code_exec_firejail()<br/>reliability_guard()"]
    end
    
    RewardConfig --> RewardMathFn
    RewardConfig --> RewardCodeFn
    
    rllm_reward_fn_math --> RewardMathFn
    rllm_reward_fn_code --> RewardCodeFn
    
    RewardMathFn --> extract_answer
    RewardCodeFn --> taco_run_test
    taco_run_test --> firejail
    
    RewardMathFn --> RewardOutput
    RewardCodeFn --> RewardOutput
```

**Component Responsibilities:**

| Component | File | Role |
|-----------|------|------|
| `RewardConfig` | [rllm/rewards/reward_types.py:10-36]() | Configures reward values and evaluation options |
| `RewardType` | [rllm/rewards/reward_types.py:37-51]() | Enumerates problem domains |
| `RewardOutput` | [rllm/rewards/reward_types.py:77-90]() | Returns reward value with correctness and metadata |
| `RewardMathFn` | [rllm/rewards/math_reward.py:18-95]() | Evaluates mathematical solutions |
| `RewardCodeFn` | [rllm/rewards/code_reward.py:397-471]() | Executes and validates code solutions |
| `rllm_reward_fn_*` | [rllm/rewards/code_reward.py:473-520](), [rllm/rewards/math_reward.py:97-127]() | Public entry points for reward evaluation |

Sources: [rllm/rewards/reward_types.py:1-90](), [rllm/rewards/code_reward.py:1-520](), [rllm/rewards/math_reward.py:1-142](), [rllm/rewards/__init__.py:1-7]()

## Dataset-Reward Integration

Reward functions are invoked based on dataset metadata embedded during preprocessing. The data pipeline standardizes different dataset formats into a common structure that includes reward configuration.

### Dataset Preparation to Reward Evaluation Flow

```mermaid
graph LR
    subgraph "Dataset Preparation [scripts/data/code_dataset.py]"
        raw_data["Raw Dataset<br/>TACO, LeetCode, etc."]
        make_map_fn["make_map_fn(split)<br/>process_fn()"]
        parquet["Parquet Files<br/>train/*.parquet<br/>test/*.parquet"]
    end
    
    subgraph "Data Structure [rllm/data/dataset_types.py]"
        TrainDataset["TrainDataset.Code<br/>TACO, LIVECODEBENCH<br/>PRIMEINTELLECT, etc."]
        TestDataset["TestDataset.Code<br/>LIVECODEBENCH<br/>HUMANEVALPLUS"]
    end
    
    subgraph "Training Runtime"
        task_info["task_info dict<br/>data_source: 'taco'<br/>ground_truth: tests<br/>problem: question"]
        agent_response["agent response<br/>code solution"]
    end
    
    subgraph "Reward Evaluation"
        dataset_routing["Dataset routing<br/>based on data_source"]
        checker["Dataset-specific checker<br/>taco_run_test()<br/>lcb_check_correctness_v2()"]
        reward_output["RewardOutput<br/>reward + test details"]
    end
    
    raw_data --> make_map_fn
    make_map_fn --> parquet
    
    TrainDataset --> parquet
    TestDataset --> parquet
    
    parquet --> task_info
    task_info --> dataset_routing
    agent_response --> dataset_routing
    
    dataset_routing --> checker
    checker --> reward_output
```

**Dataset Standardization Format:**

The preprocessing scripts ([scripts/data/code_dataset.py:35-68]()) transform raw datasets into a standardized format:

```python
{
    "data_source": "taco",  # Dataset identifier for reward routing
    "prompt": [{"role": "user", "content": question}],
    "ability": "code",
    "reward_model": {
        "style": "rule",  # Rule-based evaluation
        "ground_truth": tests  # Serialized test cases
    },
    "extra_info": {
        "split": "train",
        "index": idx,
        "task": {
            "data_source": "taco",
            "question": question,
            "ground_truth": tests
        }
    }
}
```

The `data_source` field determines which checker function is invoked at reward evaluation time ([rllm/rewards/code_reward.py:442-462]()):

| Dataset | Checker Function | Test Format |
|---------|-----------------|-------------|
| `taco`, `apps`, `code_contests` | `taco_run_test()` or `lcb_check_correctness_v2()` | Input/output pairs |
| `leetcode` | `leetcode_check_correctness()` | Functional test code |
| `livecodebench`, `codeforces`, `primeintellect` | `lcb_check_correctness_v2()` | JSON test cases |
| `kodcode` | `kodcode_check_correctness()` | Unit test file |
| `humanevalplus` | `humanevalplus_check_correctness()` | Test function code |

Sources: [scripts/data/code_dataset.py:25-69](), [rllm/data/dataset_types.py:6-57](), [rllm/rewards/code_reward.py:442-462]()

## Training Pipeline Integration

Reward functions are invoked during trajectory generation within the training loop. The reward values become the training signal for policy optimization.

### Training Loop to Reward Function Flow

```mermaid
sequenceDiagram
    participant Backend as Training Backend<br/>(Verl/Tinker)
    participant ExecEngine as Execution Engine<br/>AgentExecutionEngine
    participant Agent as Agent/LLM
    participant Env as Environment
    participant RewardFn as Reward Function<br/>RewardCodeFn/RewardMathFn
    
    Backend->>ExecEngine: Generate trajectories
    
    loop For each task
        ExecEngine->>Env: reset()
        Env-->>ExecEngine: task_info dict
        
        loop Until done
            ExecEngine->>Agent: Get response
            Agent-->>ExecEngine: action (code/solution)
            ExecEngine->>Env: step(action)
            Env-->>ExecEngine: obs, done
        end
        
        ExecEngine->>RewardFn: __call__(task_info, action)
        
        alt Code Task
            RewardFn->>RewardFn: extract_code_from_model()
            RewardFn->>RewardFn: Route to dataset checker
            RewardFn->>RewardFn: Execute code in sandbox
            RewardFn->>RewardFn: Compare outputs
        else Math Task
            RewardFn->>RewardFn: extract_answer()
            RewardFn->>RewardFn: grade_answer_mathd()
            RewardFn->>RewardFn: grade_answer_sympy()
        end
        
        RewardFn-->>ExecEngine: RewardOutput
        ExecEngine-->>Backend: Trajectory with rewards
    end
    
    Backend->>Backend: Compute advantages
    Backend->>Backend: Update policy (PPO/GRPO)
```

**Key Integration Points:**

1. **Task Info Construction**: The execution engine extracts `task_info` from the environment or workflow state, containing `data_source`, `ground_truth`, and `problem` fields.

2. **Action Capture**: Agent responses (code solutions, mathematical answers) are passed as the `action` parameter to reward functions.

3. **Reward Assignment**: The returned `RewardOutput.reward` value is attached to the trajectory and used in advantage computation (page 8.2).

4. **Metadata Logging**: The `RewardOutput.metadata` field contains detailed test results and execution information for analysis and debugging.

Sources: [rllm/rewards/code_reward.py:408-471](), [rllm/rewards/math_reward.py:29-95]()

## Reward Evaluation Process

Both code and math reward functions follow a similar evaluation pattern with domain-specific validation logic.

### Common Evaluation Pattern

```mermaid
graph TB
    subgraph "Input Processing"
        task_info["task_info dict<br/>data_source<br/>ground_truth<br/>problem"]
        action["action: str<br/>Agent response"]
    end
    
    subgraph "Response Parsing"
        extract["Domain-specific extraction"]
        code_extract["extract_code_from_model()<br/>[code_reward.py:28-42]"]
        math_extract["extract_answer()<br/>[math_utils/utils.py]"]
        
        extract --> code_extract
        extract --> math_extract
    end
    
    subgraph "Validation"
        validate["Domain-specific validation"]
        code_validate["Execute code<br/>Compare outputs<br/>Return test results"]
        math_validate["grade_answer_mathd()<br/>grade_answer_sympy()<br/>Check equivalence"]
        
        validate --> code_validate
        validate --> math_validate
    end
    
    subgraph "Reward Assignment"
        check_correct{"is_correct?"}
        correct_reward["RewardConfig.correct_reward<br/>Default: 1.0"]
        incorrect_reward["RewardConfig.incorrect_reward<br/>Default: 0.0"]
        format_error["RewardConfig.format_error_reward<br/>Default: 0.0"]
    end
    
    subgraph "Output"
        reward_output["RewardOutput<br/>reward: float<br/>is_correct: bool<br/>metadata: dict"]
    end
    
    task_info --> extract
    action --> extract
    
    code_extract --> code_validate
    math_extract --> math_validate
    
    code_validate --> check_correct
    math_validate --> check_correct
    
    check_correct -->|True| correct_reward
    check_correct -->|False| incorrect_reward
    extract -->|Parse error| format_error
    
    correct_reward --> reward_output
    incorrect_reward --> reward_output
    format_error --> reward_output
```

**Code Evaluation Steps** (details in page 5.2):

1. **Code Extraction**: Parse markdown code blocks using regex ([rllm/rewards/code_reward.py:28-42]())
2. **Dataset Routing**: Route to appropriate checker based on `data_source` ([rllm/rewards/code_reward.py:442-462]())
3. **Execution**: Run code against test cases in sandboxed environment
4. **Comparison**: Validate outputs against expected results
5. **Result**: Return pass/fail with detailed test metadata

**Math Evaluation Steps** (details in page 5.3):

1. **Answer Extraction**: Parse `\boxed{}` LaTeX format ([rllm/rewards/math_reward.py:57]())
2. **Ground Truth Processing**: Handle multiple acceptable answers ([rllm/rewards/math_reward.py:66-79]())
3. **Comparison**: Use heuristic and symbolic methods ([rllm/rewards/math_reward.py:86]())
4. **Result**: Return correctness with optional tool call bonus

Sources: [rllm/rewards/code_reward.py:397-471](), [rllm/rewards/math_reward.py:18-95](), [rllm/rewards/reward_types.py:10-90]()

## Configuration and Customization

Reward behavior is controlled through the `RewardConfig` dataclass, which provides parameters for reward values, error handling, and evaluation options.

### RewardConfig Parameters

The `RewardConfig` class ([rllm/rewards/reward_types.py:10-36]()) centralizes reward configuration:

| Parameter | Type | Default | Purpose |
|-----------|------|---------|---------|
| `correct_reward` | float | 1.0 | Reward for correct solutions |
| `incorrect_reward` | float | 0.0 | Reward for incorrect solutions |
| `format_error_reward` | float | 0.0 | Penalty for format errors (unparseable responses) |
| `unk_error_reward` | float | 0.0 | Penalty for unknown errors |
| `apply_format_reward` | bool | False | Whether to apply format penalties |
| `toolcall_bonus` | float | 0.5 | Bonus reward for successful tool usage |
| `math_reward_weight` | float | 1.0 | Weight multiplier for math rewards |
| `code_reward_weight` | float | 1.0 | Weight multiplier for code rewards |
| `cot_reward_weight` | float | 0.0 | Weight for chain-of-thought rewards |
| `use_math_orm` | bool | False | Enable LLM-based math verification |
| `use_together_code_interpreter` | bool | False | Use Together API for code execution |

### RewardOutput Structure

The `RewardOutput` dataclass ([rllm/rewards/reward_types.py:77-90]()) provides evaluation results:

- `reward`: Numerical reward value (typically 0.0 or 1.0)
- `is_correct`: Boolean correctness flag
- `metadata`: Dictionary with domain-specific details
  - Code: `all_passed`, `test_results`, `total_tests`, `passed_tests`, `error`, `output`
  - Math: Answer extraction details, comparison method used

### Entry Point Functions

Public entry points provide simplified access to reward evaluation:

**`rllm_reward_fn_code()`** ([rllm/rewards/code_reward.py:473-520]()):
```python
def rllm_reward_fn_code(
    data_source: str,          # Dataset identifier (taco, leetcode, etc.)
    llm_solution: str,          # Agent's code solution
    ground_truth: dict,         # Test cases
    **kwargs
) -> RewardOutput
```

**`rllm_reward_fn_math()`** ([rllm/rewards/math_reward.py:97-127]()):
```python
def rllm_reward_fn_math(
    data_source: str,                  # Dataset identifier
    llm_solution: str,                 # Agent's solution
    ground_truth: str | list[str],     # Acceptable answers
    extra_info: dict = None,           # Additional task info
    **kwargs
) -> RewardOutput
```

These functions instantiate the appropriate reward class with a default `RewardConfig` and evaluate the solution.

Sources: [rllm/rewards/reward_types.py:10-90](), [rllm/rewards/code_reward.py:473-520](), [rllm/rewards/math_reward.py:97-127]()

## Error Handling and Robustness

The reward system implements comprehensive error handling across multiple levels:

### Code Execution Safety
- **Sandboxing**: `reliability_guard()` disables system calls, file operations, and network access
- **Resource Limits**: Memory and CPU time constraints per execution
- **Timeout Management**: Per-test and global timeouts with process termination
- **Multiprocess Isolation**: Separate processes for code execution to prevent interference

### Evaluation Robustness
- **Multiple Test Selection**: Prioritizes longer/complex test cases when limiting test count
- **Fallback Mechanisms**: Multiple comparison methods for output validation
- **Format Error Recovery**: Graceful handling of malformed responses
- **Alternative Execution Paths**: Multiple code execution strategies per dataset

Sources: [rllm/rewards/code_utils/taco.py:635-713](), [rllm/rewards/code_utils/livecodebench.py:461-539](), [rllm/rewards/code_reward.py:73-148]()

---

