<!-- source: DeepWiki mcp.deepwiki.com · repo rllm-org/rllm · page 4 Agents and Environments · fetched 2026-11-13 -->

# Agents and Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rllm/agents/frozenlake_agent.py](rllm/agents/frozenlake_agent.py)
- [rllm/engine/agent_execution_engine.py](rllm/engine/agent_execution_engine.py)
- [rllm/environments/browsergym/browsergym.py](rllm/environments/browsergym/browsergym.py)
- [rllm/environments/frozenlake/frozenlake.py](rllm/environments/frozenlake/frozenlake.py)
- [rllm/trainer/agent_trainer.py](rllm/trainer/agent_trainer.py)

</details>



## Purpose and Scope

This document describes the agent and environment abstractions in rLLM and their domain-specific implementations. Agents define how language models interact with tasks through multi-turn reasoning, while environments provide the execution contexts for those tasks. Together, they enable reinforcement learning training across diverse problem domains.

For information about how agents and environments are orchestrated during training, see [Agent Execution Engine](#2.2). For details on reward evaluation across domains, see [Reward System](#5). For training configuration and workflows, see [Workflow Engine](#2.4).

---

## Agent and Environment Interaction Protocol

### Core Abstractions

rLLM defines two fundamental protocols for agent-environment interaction:

**BaseAgent Protocol** (`rllm/agents/agent.py`):
- Maintains conversation state via `chat_completions` property
- Implements `reset()` to initialize state for new episodes
- Processes environment observations via `update_from_env(observation, reward, done, info)`
- Processes model responses via `update_from_model(response)` and returns `Action`
- Tracks episode history in `trajectory` property containing `Trajectory` objects

**BaseEnv Protocol** (`rllm/environments/base/base_env.py`):
- Implements `reset()` returning `(observation: str, info: dict)`
- Implements `step(action)` returning `(observation: str, reward: float, done: bool, info: dict)`
- Implements `close()` for resource cleanup
- Implements `from_dict(task_dict)` class method for instantiation from task specifications
- Implements `is_multithread_safe()` class method indicating thread-safety for concurrent execution

### Interaction Flow

```mermaid
sequenceDiagram
    participant AEE as AgentExecutionEngine
    participant Agent as BaseAgent
    participant Env as BaseEnv
    participant RE as RolloutEngine
    participant Parser as ChatTemplateParser

    AEE->>Env: reset()
    Env-->>AEE: observation, info
    AEE->>Agent: update_from_env(obs, reward=0, done=False, info)
    
    loop Each Step
        Agent->>Agent: build chat_completions
        AEE->>Parser: parse(chat_completions)
        Parser-->>AEE: formatted_prompt
        AEE->>RE: get_model_response(prompt)
        RE-->>AEE: model_output (text, tokens, logprobs)
        AEE->>Agent: update_from_model(response)
        Agent-->>AEE: Action
        AEE->>Env: step(action)
        Env-->>AEE: next_obs, reward, done, info
        AEE->>Agent: update_from_env(next_obs, reward, done, info)
        
        alt Episode Complete
            break done == True
            end
        end
    end
    
    AEE->>Env: close()
```

**Sources:** [rllm/engine/agent_execution_engine.py:180-429](), [rllm/agents/agent.py]()

### Data Structures

The interaction generates structured trajectory data:

| Structure | Description | Key Fields |
|-----------|-------------|------------|
| `Step` | Single interaction turn | `observation`, `action`, `reward`, `done`, `thought`, `model_response`, `chat_completions`, `info`, `mc_return` |
| `Trajectory` | Sequence of steps for one episode | `steps: list[Step]`, `task: dict`, `reward: float`, `name: str` |
| `Action` | Wrapper for agent actions | `action: str` - the action string to execute in environment |
| `Episode` | Container for workflow executions | `trajectories: list[Trajectory]`, `task: dict`, `is_correct: bool`, `metrics: dict` |

**Sources:** [rllm/agents/agent.py:1-100]()

---

## Software Engineering Domain

### Architecture Overview

```mermaid
graph TB
    subgraph "Task Input"
        GH["GitHub Issue<br/>(instance_id, repo, problem_statement)"]
        DS["Dataset<br/>R2E-Gym/SWE-Bench"]
    end
    
    subgraph "SWE Environment"
        SWEEnv["SWEEnv<br/>rllm/environments/swe/swe.py"]
        R2E["RepoEnv<br/>r2egym.agenthub.environment.env"]
        Docker["Docker/Kubernetes<br/>Sandboxed Repository"]
        Tools["Command Files"]
        
        SWEEnv -->|wraps| R2E
        R2E -->|manages| Docker
        R2E -->|loads| Tools
    end
    
    subgraph "SWE Agent"
        SWEAgent["SWEAgent<br/>rllm/agents/swe_agent.py"]
        Scaffold["Scaffold Type<br/>r2egym/sweagent"]
        SysPrompt["System Prompts<br/>SWE_SYSTEM_PROMPT"]
        
        SWEAgent -->|uses| Scaffold
        SWEAgent -->|formats with| SysPrompt
    end
    
    subgraph "Agent Actions"
        FileEdit["file_editor<br/>view/create/str_replace/insert"]
        Search["search<br/>term + path"]
        Bash["execute_bash<br/>cmd"]
        Finish["finish<br/>submit"]
    end
    
    GH --> DS
    DS --> SWEEnv
    SWEEnv --> SWEAgent
    SWEAgent --> FileEdit
    SWEAgent --> Search
    SWEAgent --> Bash
    SWEAgent --> Finish
```

**Sources:** [rllm/environments/swe/swe.py](), [rllm/agents/swe_agent.py](), [rllm/agents/system_prompts.py:77-192]()

### SWEEnv Implementation

The `SWEEnv` class ([rllm/environments/swe/swe.py:47-189]()) provides a wrapper around R2E-Gym's `RepoEnv`:

**Initialization Parameters:**
- `entry: dict` - Task specification containing `instance_id`, `repo`, `problem_statement`, test files
- `backend: str` - Execution backend (`"docker"` or `"kubernetes"`)
- `scaffold: str` - Command scaffold type (`"r2egym"` or `"sweagent"`)
- `step_timeout: int` - Maximum seconds per step (default: 90)
- `reward_timeout: int` - Maximum seconds for reward computation (default: 300)

**Key Methods:**
- `reset()` returns task instruction string and info dict
- `step(action: str | Action)` executes commands and returns `(observation, reward, done, info)`
- `compute_final_reward()` runs test suite in sandboxed environment and returns pass/fail reward
- `from_dict(extra_info: dict)` factory method for creating instances from task dictionaries

**Scaffold Variants:**

The environment supports two command scaffolds defined by R2E-Gym:

| Scaffold | Command Files | Description |
|----------|---------------|-------------|
| `r2egym` | `file_editor.py`, `search.py`, `execute_bash.py`, `finish.py` | Advanced file editor with fine-grained control |
| `sweagent` | `str_replace_editor.py`, `execute_bash.py`, `submit.py` | Simple string-based editor |

**Sources:** [rllm/environments/swe/swe.py:24-36]()

### SWEAgent Implementation

The `SWEAgent` class ([rllm/agents/swe_agent.py:61-189]()) manages conversation state and action formatting:

**Agent Configuration:**
- `use_fn_calling: bool` - Whether to use function calling format (default: `False`)
- `format_model_response: bool` - Whether to reformat responses (default: `False`)  
- `scaffold: str` - Must match environment scaffold (`"r2egym"` or `"sweagent"`)

**System Prompts:**
- `SWE_SYSTEM_PROMPT` - XML-based function calling format ([rllm/agents/system_prompts.py:80-191]())
- `SWEAGENT_SYSTEM_PROMPT` - String replacement editor format ([rllm/agents/system_prompts.py:193-250]())

**Action Parsing:**

Actions are formatted as XML strings:
```xml
<function=file_editor>
<parameter=command>view</parameter>
<parameter=path>/testbed/myfile.py</parameter>
</function>
```

The `parse_xml_response()` function ([rllm/agents/swe_agent.py:29-56]()) extracts thought and action components from model responses.

**State Management:**
- `messages: list[dict]` - Conversation history with system, user, assistant roles
- `step: int` - Current step counter
- Automatically appends remaining steps warnings when approaching `max_steps`
- Injects token limit warnings when exceeding `TOKEN_WARNING_THRESHOLD` (28000 tokens)

**Sources:** [rllm/agents/swe_agent.py:61-189](), [rllm/agents/system_prompts.py:77-304]()

### Example Usage

```python
from rllm.environments.swe.swe import SWEEnv
from rllm.agents.swe_agent import SWEAgent
from datasets import load_dataset

# Load task
ds = load_dataset("R2E-Gym/SWE-Bench-Verified", split="test")
task = ds[0]

# Initialize environment
env = SWEEnv(
    entry=task,
    backend='kubernetes',
    scaffold='r2egym',
    step_timeout=90
)

# Initialize agent  
agent = SWEAgent(
    use_fn_calling=False,
    scaffold='r2egym'
)

# Environment lifecycle
observation, info = env.reset()
agent.update_from_env(observation, reward=0, done=False, info=info)

# Agent generates action via model
# action = agent.update_from_model(model_response)
# next_obs, reward, done, info = env.step(action)

env.close()
```

**Sources:** [examples/swe/README.md:62-75]()

---

## Web Navigation Domain

### BrowserGymEnv Architecture

```mermaid
graph TB
    subgraph "Process Isolation"
        Parent["Parent Process<br/>BrowserGymEnv"]
        Child["Child Process<br/>_worker"]
        Pipe["multiprocessing.Pipe<br/>IPC Channel"]
        
        Parent <-->|send/recv| Pipe
        Pipe <-->|send/recv| Child
    end
    
    subgraph "Browser Automation"
        Child --> GymEnv["gym.make(env_id)"]
        GymEnv --> BrowserGym["BrowserGym Environment"]
        BrowserGym --> Playwright["Playwright/Selenium"]
        Playwright --> Chrome["Chromium Browser<br/>--no-sandbox<br/>--incognito"]
    end
    
    subgraph "Supported Environments"
        MiniWoB["browsergym/miniwob<br/>Simple Web Tasks"]
        WebArena["browsergym/webarena<br/>Complex Navigation"]
        OpenEnded["browsergym/openended<br/>Custom Tasks"]
    end
    
    BrowserGym --> MiniWoB
    BrowserGym --> WebArena
    BrowserGym --> OpenEnded
```

**Sources:** [rllm/environments/browsergym/browsergym.py:1-91]()

### BrowserGymEnv Implementation

The `BrowserGymEnv` class ([rllm/environments/browsergym/browsergym.py:8-91]()) uses multiprocessing to isolate browser environments:

**Initialization:**
```python
def __init__(self, env_id="browsergym/openended", task=None, **env_kwargs):
    self.parent_conn, self.child_conn = mp.Pipe()
    self.process = mp.Process(
        target=self._worker, 
        args=(self.child_conn, env_id, task, env_kwargs)
    )
    self.process.start()
```

**Worker Process** ([rllm/environments/browsergym/browsergym.py:15-58]()) handles browser automation:
- Imports `browsergym.miniwob` to register environments
- Creates `gym.make()` with browser arguments including `--no-sandbox`, `--disable-gpu`, `--incognito`
- Listens for commands via pipe: `reset`, `step`, `close`
- Manages browser lifecycle isolated from main process

**Thread Safety:**
- Returns `True` for `is_multithread_safe()` because each instance runs in separate process
- Enables concurrent execution of multiple browser instances via `AsyncAgentExecutionEngine`

**Timeout Handling:**
- Optional `timeout` parameter for operation timeouts
- Raises `TimeoutError` if operations exceed specified duration

**Sources:** [rllm/environments/browsergym/browsergym.py:8-91]()

### Web Agent System Prompts

Web agents use specialized system prompts for different task complexities:

**MiniWoB Prompt** ([rllm/agents/system_prompts.py:1-17]()):
- Focuses on single-step actions
- Emphasizes avoiding repeated actions
- Action format: wrapped in triple backticks
- Guidelines for element selection and scroll operations

**WebArena Prompt** ([rllm/agents/system_prompts.py:37-74]()):
- Supports complex multi-step navigation
- Uses numerical labels for web elements
- Action types: `Click [Label]`, `Type [Label]; [Content]`, `Scroll [Label]; [up/down]`, `Wait`, `GoBack`, `ANSWER; [content]`
- Special guidelines for OpenStreetMap usage
- Requires final `ANSWER` action only after all subtasks complete

**Key Guidelines Enforced:**
- Execute one action per iteration
- Avoid repeating actions if webpage unchanged
- Focus on numerical labels in top-left corners
- Use filter/sort functions for queries with conditions
- Close popups with `GoBack` action

**Sources:** [rllm/agents/system_prompts.py:1-74]()

---

## Mathematical Reasoning and Code Generation

### Math Domain

Mathematical reasoning agents solve problems through multi-turn reasoning without interactive environments:

**Interaction Pattern:**
- Single-turn or multi-turn reasoning based on problem complexity
- No `BaseEnv` implementation - problems passed directly as prompts
- Output formatted with LaTeX in `<answer>...</answer>` tags
- Support for both free-response and multiple-choice formats

**Problem Types:**
- Competition mathematics (AIME, AMC, Olympiad)
- Symbolic computation requiring step-by-step reasoning
- Multiple-choice with option selection

**Answer Extraction:**
- Free response: Extract boxed answer `\boxed{...}` or tagged answer
- Multiple choice: Match to option letter (A/B/C/D/E)
- Numeric: Parse and compare with tolerance
- Symbolic: Use SymPy for algebraic equivalence

**Sources:** Based on system prompts and reward functions, though specific math agent implementations may vary by use case.

### Code Generation Domain

Code generation agents produce standalone solutions without step-by-step environment interaction:

**Task Flow:**
1. Receive problem statement (e.g., LeetCode, Codeforces, TACO)
2. Generate complete solution code
3. Extract code from response (markdown or XML format)
4. Execute in sandboxed environment with unit tests
5. Return binary pass/fail reward

**Execution Safety:**
- Sandboxed via `firejail` or Docker containers
- Resource limits: memory, CPU time, file handles
- Timeout enforcement per test case
- No network access

**Code Formats:**
- Function-based: Define function matching signature
- stdin/stdout: Read from stdin, write to stdout
- Multiple test cases with expected outputs

**Supported Platforms:**
- LeetCode: `leetcode_check_correctness`
- Codeforces: `codeforces_check_correctness`
- TACO/APPS: `taco_run_test`
- LiveCodeBench: `lcb_check_correctness`
- HumanEval+: `humanevalplus_check_correctness`

**Sources:** [rllm/rewards/code_utils/]() - specific reward implementations documented in [Code Evaluation](#5.2)

---

## Classic RL Environments

### FrozenLake Environment

```mermaid
graph TB
    subgraph "FrozenLake Grid World"
        Grid["8x8 Grid<br/>Random Start/Goal"]
        Tiles["Tile Types<br/>F=Frozen, H=Hole, S=Start, G=Goal"]
        Slippery["is_slippery<br/>Stochastic Transitions"]
        
        Grid --> Tiles
        Grid --> Slippery
    end
    
    subgraph "FrozenLakeEnv"
        GymBase["GymFrozenLakeEnv<br/>Base Class"]
        BaseEnv["BaseEnv<br/>rLLM Interface"]
        FLEnv["FrozenLakeEnv<br/>rllm/environments/frozenlake/"]
        
        FLEnv ---|inherits| GymBase
        FLEnv ---|implements| BaseEnv
    end
    
    subgraph "Action Space"
        CustomAction["Custom Actions<br/>0=None, 1=Left, 2=Down, 3=Right, 4=Up"]
        GymAction["Gym Actions<br/>0=Left, 1=Down, 2=Right, 3=Up"]
        Mapping["action_map<br/>{1:0, 2:1, 3:2, 4:3}"]
        
        CustomAction --> Mapping
        Mapping --> GymAction
    end
    
    subgraph "Observation Rendering"
        State["Grid State<br/>numpy array"]
        Render["render()<br/>mode=tiny_rgb_array"]
        TextObs["Text Observation<br/>P _ _ G<br/>O _ _ O"]
        
        State --> Render
        Render --> TextObs
    end
    
    Grid --> FLEnv
    FLEnv --> CustomAction
    FLEnv --> State
```

**Sources:** [rllm/environments/frozenlake/frozenlake.py:94-296]()

### FrozenLakeEnv Implementation

The `FrozenLakeEnv` class ([rllm/environments/frozenlake/frozenlake.py:94-296]()) wraps Gymnasium's FrozenLake with text-based observations:

**Environment Generation:**
- `generate_random_map(size, p, seed)` creates valid maps with guaranteed path from start to goal
- DFS validation ensures solvability within `MAX_STEPS` (default: 5)
- Random placement of start (S) and goal (G) positions

**Observation Rendering:**

| Mode | Description | Example Output |
|------|-------------|----------------|
| `tiny_rgb_array` | Text grid with symbols | `P _ _ _\nO _ _ O\nO _ _ G` |
| `list` | List of row strings | `["P _ _", "O _ _", ...]` |
| `state` | Integer array | `[[0,1,1], [2,1,1], ...]` |
| `rgb_array` | Gymnasium rendering | Full graphical output |

**Symbol Mapping:**
- `P` (0): Player current position
- `_` (1): Frozen tile (safe)
- `O` (2): Hole (terminates episode)
- `G` (3): Goal (success)
- `X` (4): Player fell in hole
- `√` (5): Player reached goal

**Action Space:**

Custom action space starts at 1 (vs Gymnasium's 0-based):
```python
ACTION_LOOKUP = {
    0: "None",    # Invalid action
    1: "Left",    # Mapped to Gym action 0
    2: "Down",    # Mapped to Gym action 1
    3: "Right",   # Mapped to Gym action 2
    4: "Up"       # Mapped to Gym action 3
}
```

**Reward Structure:**
- Reach goal: `+1.0`
- Fall in hole: `0`
- Invalid action: `0` (no penalty)
- Slippery tiles: Stochastic 1/3 probability of perpendicular movement

**Sources:** [rllm/environments/frozenlake/frozenlake.py:22-296]()

### FrozenLakeAgent Implementation

The `FrozenLakeAgent` class ([rllm/agents/frozenlake_agent.py:13-236]()) demonstrates agentic reasoning for grid navigation:

**System Prompts:**

Two prompt variants available ([rllm/agents/frozenlake_agent.py:15-123]()):

1. **SYSTEM_PROMPT** - Basic instructions with rules and action format
2. **MULTI_SHOT_SYSTEM_PROMPT** - Includes 5 example interactions showing:
   - Reasoning about player/goal positions
   - Planning optimal paths
   - Avoiding holes
   - Handling edge cases (player near goal but not overlapping)

**Configuration Options:**
```python
def __init__(
    self,
    max_steps: int | None = None,
    use_accumulate_thinking: bool = True,
    use_multistep_prompt: bool = False,
    use_accumulate_history: bool = True
)
```

**Response Processing:**

The agent parses model responses to extract actions ([rllm/agents/frozenlake_agent.py:186-207]()):
1. Extract text within triple backticks: ` ```action``` `
2. Map direction text to action numbers: `{"left": 1, "down": 2, "right": 3, "up": 4}`
3. Handle both text format ("left") and numeric format ("1")
4. Return invalid action (0) if parsing fails

**Observation Enhancement:**

The agent adds contextual information to environment observations ([rllm/agents/frozenlake_agent.py:136-163]()):
- Detects if position unchanged from previous step → adds invalid action warning
- Injects remaining steps counter when approaching `max_steps`
- Formats observation with step number

**Chat History Management:**

Two modes controlled by `use_accumulate_history`:
- `True`: Maintains full conversation history
- `False`: Keeps only system prompt and most recent user message (reduces context length)

**Sources:** [rllm/agents/frozenlake_agent.py:13-236]()

---

## Common Infrastructure

### Rollout Engine Integration

All agents interact with language models through the `RolloutEngine` abstraction:

```mermaid
graph LR
    subgraph "Agent Layer"
        Agent["BaseAgent<br/>chat_completions"]
    end
    
    subgraph "Execution Engine"
        AEE["AgentExecutionEngine<br/>get_model_response()"]
        Parser["ChatTemplateParser<br/>format messages"]
    end
    
    subgraph "Rollout Engines"
        OpenAI["OpenAIEngine<br/>API calls"]
        Verl["VerlEngine<br/>vLLM/SGLang"]
        Tinker["TinkerEngine<br/>Service client"]
    end
    
    subgraph "Model Response"
        Output["ModelOutput<br/>text, tokens, logprobs"]
    end
    
    Agent --> AEE
    AEE --> Parser
    Parser --> OpenAI
    Parser --> Verl
    Parser --> Tinker
    
    OpenAI --> Output
    Verl --> Output
    Tinker --> Output
    Output --> Agent
```

**Sources:** [rllm/engine/agent_execution_engine.py:129-164](), for more details see [Rollout Engines](#2.5)

### Agent-Environment Coordination

The `AgentExecutionEngine` orchestrates parallel agent-environment interactions:

**Execution Modes:**

| Mode | Class | Description | Use Case |
|------|-------|-------------|----------|
| Token | `AgentExecutionEngine` | Returns tokenized trajectories | Training with PPO/GRPO |
| Text | `AgentExecutionEngine` | Returns `Trajectory` objects | Analysis and debugging |
| Conversation | `AgentExecutionEngine` | Returns chat completion messages | Few-shot learning |
| Step | `AgentExecutionEngine` | Returns step-by-step results | Step-wise reward assignment |

**Parallel Execution:**

The engine supports concurrent trajectory generation ([rllm/engine/agent_execution_engine.py:504-551]()):
- Uses `asyncio.Semaphore` to limit concurrency to `n_parallel_agents`
- ThreadPoolExecutor for environment operations (step, reset, close)
- Async model inference via rollout engines
- Progress tracking with colored console output

**Trajectory Filtering:**

Optional `overlong_filter` parameter masks out trajectories that:
- Exceed maximum response length (`TRUNCATION`)
- Hit maximum steps (`MAX_STEPS`)
- Timeout (`TIMEOUT`)

This prevents training on incomplete or low-quality episodes.

**Token Assembly:**

The `assemble_steps()` method ([rllm/engine/agent_execution_engine.py:430-491]()) converts step-by-step interactions into continuous token sequences:
1. Verifies prompt tokens are cumulative across steps
2. Constructs response tokens: `completion_ids + next_prompt_ids + ...`
3. Generates response masks: `[1, 1, ..., 0, 0, ..., 1, 1, ...]` (1 for completions, 0 for prompts)
4. Detects token mismatches from retokenization and optionally filters them

**Sources:** [rllm/engine/agent_execution_engine.py:26-622]()

### Multi-Agent Coordination

For workflow-based training involving multiple agents (e.g., solver-judge), the `Episode` structure ([rllm/agents/agent.py:100-110]()) coordinates trajectories:

```python
@dataclass
class Episode:
    id: str
    task: dict
    trajectories: list[Trajectory]  # Multiple agent trajectories
    is_correct: bool
    metrics: dict = field(default_factory=dict)
```

This enables:
- Training multiple agents in a single episode
- Assigning different rewards to different agent roles
- Computing episode-level metrics aggregating across agents

**Sources:** [rllm/agents/agent.py:100-110](), [examples/solver_judge/solver_judge_flow_colab.ipynb:300-343]()

---

## Environment Selection and Configuration

### Task Loading

Environments are instantiated from task dictionaries using the `from_dict()` factory method:

```python
# SWE tasks
task = {
    "instance_id": "django__django-12345",
    "repo": "django/django",
    "problem_statement": "Fix bug in...",
    "backend": "kubernetes",
    "scaffold": "r2egym"
}
env = SWEEnv.from_dict(task)

# FrozenLake tasks
task = {
    "size": 8,
    "seed": 42,
    "p": 0.8,
    "max_steps": 5,
    "is_slippery": False
}
env = FrozenLakeEnv.from_dict(task)
```

**Sources:** [rllm/environments/swe/swe.py:163-188](), [rllm/environments/frozenlake/frozenlake.py:293-295]()

### Dataset Integration

rLLM environments integrate with the dataset system for training:

**Parquet Format Requirements:**
- `data_source`: Environment type identifier
- `extra_info`: JSON string containing task parameters
- Additional fields for reward functions (`ground_truth`, etc.)

**Dataset Preparation Example:**
```python
from rllm.data.dataset import DatasetRegistry
from datasets import load_dataset

# Load and preprocess
hf_dataset = load_dataset("R2E-Gym/SWE-Bench-Verified", split="test")
dataset = DatasetRegistry.register_dataset("swe", hf_dataset, "test")

# Access in training
for task in dataset:
    env = SWEEnv.from_dict(task)
    # ... training loop
```

**Sources:** [rllm/data/dataset.py](), for full details see [Dataset Preparation](#6.1)

### Multi-threading Safety

Environment implementations declare thread safety:

```python
@staticmethod
def is_multithread_safe() -> bool:
    return True  # or False
```

This enables the execution engine to determine whether to:
- Use `AsyncAgentExecutionEngine` for concurrent execution (when `True`)
- Use sequential execution (when `False`)
- Validate at runtime ([rllm/engine/agent_execution_engine.py:88-89]())

**Thread-Safe Environments:**
- `BrowserGymEnv`: Process-isolated browser instances
- Most environments: Stateless or proper state isolation

**Thread-Unsafe Environments:**
- Environments with shared global state
- Environments requiring sequential access to resources

**Sources:** [rllm/environments/browsergym/browsergym.py:88-90](), [rllm/engine/agent_execution_engine.py:88-89]()

---

