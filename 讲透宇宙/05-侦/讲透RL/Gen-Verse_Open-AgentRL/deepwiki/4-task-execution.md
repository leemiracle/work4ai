<!-- source: DeepWiki mcp.deepwiki.com · repo Gen-Verse/Open-AgentRL · page 4 Task Execution · fetched 2026-11-13 -->

# Task Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [OSWorld-main/README.md](OSWorld-main/README.md)
- [OSWorld-main/desktop_env/desktop_env.py](OSWorld-main/desktop_env/desktop_env.py)

</details>



This document explains how to execute tasks in OSWorld, covering the complete task execution lifecycle from environment initialization through action execution and evaluation. Task execution follows a standard reinforcement learning pattern with `reset()`, `step()`, and `evaluate()` methods provided by the `DesktopEnv` gym interface.

For details on defining task configurations, see [Task Configuration](#4.1). For evaluation specifics, see [Evaluation System](#5). For VM provider setup, see [VM Providers](#6).

## Task Execution Lifecycle

OSWorld tasks follow a three-phase execution cycle implemented in the `DesktopEnv` class:

1. **Reset Phase**: Initialize or restore VM state and configure task environment
2. **Execution Phase**: Execute agent actions in a loop until completion or max steps
3. **Evaluation Phase**: Assess task completion by comparing result state to expected outcomes

### Reset-Step-Evaluate Flow

```mermaid
sequenceDiagram
    participant Agent
    participant DesktopEnv
    participant Provider
    participant SetupController
    participant PythonController
    participant VM

    Note over Agent,VM: RESET PHASE
    Agent->>DesktopEnv: reset(task_config)
    DesktopEnv->>DesktopEnv: _set_task_info(task_config)
    
    alt is_environment_used == True
        DesktopEnv->>Provider: revert_to_snapshot(snapshot_name)
        Provider->>VM: Restore to "init_state"
        VM-->>Provider: State restored
        DesktopEnv->>Provider: start_emulator()
        Provider->>VM: Power on
        DesktopEnv->>DesktopEnv: _start_emulator()
    else is_environment_used == False
        Note over DesktopEnv: Skip snapshot revert (optimization)
    end
    
    DesktopEnv->>SetupController: setup(config, use_proxy)
    SetupController->>VM: Download files, configure proxy, login
    VM-->>SetupController: Setup complete
    
    DesktopEnv->>DesktopEnv: _get_obs()
    DesktopEnv->>PythonController: get_screenshot()
    PythonController->>VM: HTTP :5000 /screenshot
    VM-->>PythonController: screenshot.png
    DesktopEnv-->>Agent: observation

    Note over Agent,VM: EXECUTION PHASE
    loop until done or max_steps
        Agent->>DesktopEnv: step(action)
        DesktopEnv->>DesktopEnv: _step_no += 1
        
        alt action_space == "pyautogui"
            DesktopEnv->>DesktopEnv: _fix_pyautogui_less_than_bug()
            DesktopEnv->>PythonController: execute_python_command(fixed_command)
        else action_space == "computer_13"
            DesktopEnv->>PythonController: execute_action(action)
        end
        
        PythonController->>VM: HTTP :5000 /execute
        VM-->>PythonController: execution result
        
        DesktopEnv->>DesktopEnv: _get_obs()
        DesktopEnv-->>Agent: obs, reward, done, info
    end

    Note over Agent,VM: EVALUATION PHASE
    Agent->>DesktopEnv: evaluate()
    DesktopEnv->>SetupController: setup(postconfig)
    DesktopEnv->>DesktopEnv: result_getter(self, config)
    DesktopEnv->>PythonController: Query VM state
    PythonController->>VM: HTTP :5000 (various endpoints)
    VM-->>PythonController: state data
    PythonController-->>DesktopEnv: result_state
    
    opt expected_getter exists
        DesktopEnv->>DesktopEnv: expected_getter(self, config)
        DesktopEnv-->>DesktopEnv: expected_state
    end
    
    DesktopEnv->>DesktopEnv: metric(result_state, expected_state)
    DesktopEnv-->>Agent: score (0.0 - 1.0)
```

**Sources**: [OSWorld-main/desktop_env/desktop_env.py:242-304](), [OSWorld-main/desktop_env/desktop_env.py:381-423](), [OSWorld-main/desktop_env/desktop_env.py:425-488]()

### Reset Phase Implementation

The `reset()` method in `DesktopEnv` initializes the environment for a new task:

| Operation | Description | Code Reference |
|-----------|-------------|----------------|
| Counter Reset | Increments `_traj_no`, resets `_step_no`, clears `action_history` | [desktop_env.py:248-250]() |
| Snapshot Optimization | Checks `is_environment_used` flag to skip unnecessary snapshot reverts | [desktop_env.py:267-276]() |
| Snapshot Revert | Calls `_revert_to_snapshot()` if environment has been modified | [desktop_env.py:222-232]() |
| Emulator Start | Invokes `_start_emulator()` to power on VM and initialize controllers | [desktop_env.py:198-220]() |
| Proxy Configuration | Sets up proxy if `task_config["proxy"]` is True and `enable_proxy` is enabled | [desktop_env.py:279-281]() |
| Task Setup | Calls `SetupController.setup()` with task config | [desktop_env.py:285]() |
| Observation Return | Calls `_get_obs()` to capture initial state | [desktop_env.py:303-304]() |

The `is_environment_used` flag optimization is critical for cloud providers:

```python
# Provider-specific initialization
if self.provider_name in {"docker", "aws", "gcp", "azure", "aliyun", "volcengine"}:
    self.is_environment_used = False  # Clean state on start
elif self.provider_name in {"vmware", "virtualbox"}:
    self.is_environment_used = True   # Dirty state on start
```

This prevents unnecessary snapshot operations on AWS/Docker where instances start clean, reducing reset time from ~30 seconds to ~5 seconds per task.

**Sources**: [OSWorld-main/desktop_env/desktop_env.py:161-166](), [OSWorld-main/desktop_env/desktop_env.py:256-276]()

### Step Phase Implementation

The `step()` method executes agent actions and returns observations:

```mermaid
graph TB
    step["step(action, pause=2)"]
    step --> increment["_step_no += 1"]
    increment --> mark_used["is_environment_used = True"]
    mark_used --> record["action_history.append(action)"]
    record --> check_special{"action in ['WAIT', 'FAIL', 'DONE']?"}
    
    check_special -->|Yes| handle_special["Handle special action"]
    handle_special --> wait_check{"action == 'WAIT'?"}
    wait_check -->|Yes| sleep["time.sleep(pause)"]
    wait_check -->|No| fail_check{"action == 'FAIL'?"}
    fail_check -->|Yes| set_fail["done=True, info={'fail': True}"]
    fail_check -->|No| set_done["done=True, info={'done': True}"]
    
    check_special -->|No| check_space{"action_space?"}
    
    check_space -->|"computer_13"| exec_action["controller.execute_action(action)"]
    check_space -->|"pyautogui"| fix_bug["_fix_pyautogui_less_than_bug(action)"]
    check_space -->|"claude_computer_use"| fix_bug
    
    fix_bug --> exec_python["controller.execute_python_command(fixed_command)"]
    
    exec_action --> pause["time.sleep(pause)"]
    exec_python --> pause
    sleep --> pause
    set_fail --> pause
    set_done --> pause
    
    pause --> get_obs["_get_obs()"]
    get_obs --> return["return obs, reward, done, info"]
```

The `_fix_pyautogui_less_than_bug()` function addresses a known PyAutoGUI issue where typing '<' produces '>' instead:

- Converts `pyautogui.press('<')` to `pyautogui.hotkey("shift", ",")`
- Splits `pyautogui.typewrite()` calls containing '<' into multiple operations
- Handles Unicode escapes like `\u003c`

**Sources**: [OSWorld-main/desktop_env/desktop_env.py:381-423](), [OSWorld-main/desktop_env/desktop_env.py:26-92]()

### Evaluate Phase Implementation

The `evaluate()` method compares VM state against expected outcomes:

```mermaid
graph TB
    evaluate["evaluate()"]
    evaluate --> postconfig["setup_controller.setup(postconfig)"]
    postconfig --> check_infeasible{"evaluator['func'] == 'infeasible'?"}
    
    check_infeasible -->|Yes| check_fail_1{"action_history[-1] == 'FAIL'?"}
    check_fail_1 -->|Yes| return_1["return 1"]
    check_fail_1 -->|No| return_0a["return 0"]
    
    check_infeasible -->|No| check_fail_2{"action_history[-1] == 'FAIL'?"}
    check_fail_2 -->|Yes| return_0b["return 0"]
    check_fail_2 -->|No| check_multiple{"type(metric) == list?"}
    
    check_multiple -->|Yes| loop_metrics["for idx, metric in enumerate(self.metric)"]
    loop_metrics --> get_result["result_state = result_getter[idx](self, config)"]
    get_result --> check_expected{"expected_getter[idx]?"}
    check_expected -->|Yes| get_expected["expected_state = expected_getter[idx](self, config)"]
    check_expected -->|No| call_metric_no_exp["metric(result_state, **options)"]
    get_expected --> call_metric["metric(result_state, expected_state, **options)"]
    
    call_metric --> check_conj{"metric_conj?"}
    call_metric_no_exp --> check_conj
    check_conj -->|"and" & metric==0| return_0c["return 0"]
    check_conj -->|"or" & metric==1| return_1b["return 1"]
    check_conj -->|else| append["results.append(metric)"]
    
    append --> check_more{"More metrics?"}
    check_more -->|Yes| loop_metrics
    check_more -->|No| aggregate{"metric_conj?"}
    aggregate -->|"and"| avg["return sum(results)/len(results)"]
    aggregate -->|"or"| max["return max(results)"]
    
    check_multiple -->|No| single_result["result_state = result_getter(self, config)"]
    single_result --> single_expected{"expected_getter?"}
    single_expected -->|Yes| single_exp["expected_state = expected_getter(self, config)"]
    single_expected -->|No| single_metric_no_exp["return metric(result_state, **options)"]
    single_exp --> single_metric["return metric(result_state, expected_state, **options)"]
```

**Sources**: [OSWorld-main/desktop_env/desktop_env.py:425-488]()

## Single Environment Execution

Single-threaded task execution uses `run.py`, which executes tasks sequentially in a single VM instance.

### run.py Workflow

```mermaid
graph TB
    start["run.py"]
    start --> parse["argparse: Parse CLI arguments"]
    parse --> init_env["DesktopEnv(provider_name, path_to_vm, ...)"]
    init_env --> init_agent["Initialize Agent (e.g., GPT4VAgent)"]
    init_agent --> load_tasks["Load task configs from evaluation_examples/"]
    
    load_tasks --> loop_tasks["for task_config in task_configs"]
    loop_tasks --> reset["obs = env.reset(task_config)"]
    reset --> loop_steps["for step in range(max_steps)"]
    
    loop_steps --> agent_predict["action = agent.predict(obs, task_instruction)"]
    agent_predict --> env_step["obs, reward, done, info = env.step(action)"]
    env_step --> save_trajectory["Save screenshot, action to result_dir"]
    save_trajectory --> check_done{"done?"}
    
    check_done -->|Yes| evaluate["score = env.evaluate()"]
    check_done -->|No| check_max{"step >= max_steps?"}
    check_max -->|Yes| evaluate
    check_max -->|No| loop_steps
    
    evaluate --> save_result["Save score, trajectory to results/"]
    save_result --> check_more{"More tasks?"}
    check_more -->|Yes| loop_tasks
    check_more -->|No| close["env.close()"]
    close --> end["Exit"]
```

**Example command** (from README.md):

```bash
python run.py \
    --provider_name vmware \
    --path_to_vm Ubuntu/Ubuntu.vmx \
    --headless \
    --observation_type screenshot \
    --model gpt-4o \
    --sleep_after_execution 3 \
    --max_steps 15 \
    --result_dir ./results \
    --client_password password
```

**Key Parameters**:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `--provider_name` | VM provider: vmware, virtualbox, docker, aws | vmware |
| `--path_to_vm` | Path to VM file (.vmx for VMware) | Auto-selected |
| `--headless` | Run VM without GUI | False |
| `--observation_type` | screenshot, a11y_tree, terminal | screenshot |
| `--model` | Agent model (gpt-4o, claude-3-5-sonnet, etc.) | gpt-4o |
| `--max_steps` | Maximum steps per task | 15 |
| `--sleep_after_execution` | Pause duration after each action (seconds) | 3 |
| `--result_dir` | Directory for results | ./results |

**Sources**: [OSWorld-main/README.md:141-153]()

## Parallel Environment Execution

Multi-threaded task execution uses `run_multienv.py`, which executes tasks in parallel across multiple VM instances.

### run_multienv.py Workflow

```mermaid
graph TB
    start["run_multienv.py"]
    start --> parse["argparse: Parse CLI arguments + num_envs"]
    parse --> load_tasks["Load all task configs"]
    load_tasks --> init_pool["Initialize process pool with num_envs workers"]
    
    init_pool --> worker_init["Each worker: Initialize DesktopEnv + Agent"]
    worker_init --> distribute["Distribute tasks across workers"]
    
    distribute --> parallel["Execute tasks in parallel"]
    parallel --> worker1["Worker 1: Task subset 1"]
    parallel --> worker2["Worker 2: Task subset 2"]
    parallel --> workerN["Worker N: Task subset N"]
    
    worker1 --> exec1["for task in subset:<br/>reset() → step loop → evaluate()"]
    worker2 --> exec2["for task in subset:<br/>reset() → step loop → evaluate()"]
    workerN --> execN["for task in subset:<br/>reset() → step loop → evaluate()"]
    
    exec1 --> results1["Save to result_dir/worker_1/"]
    exec2 --> results2["Save to result_dir/worker_2/"]
    execN --> resultsN["Save to result_dir/worker_N/"]
    
    results1 --> aggregate["Aggregate all results"]
    results2 --> aggregate
    resultsN --> aggregate
    
    aggregate --> cleanup["Close all environments"]
    cleanup --> end["Exit"]
```

**Example command** (from README.md):

```bash
python run_multienv.py \
    --provider_name docker \
    --headless \
    --observation_type screenshot \
    --model gpt-4o \
    --sleep_after_execution 3 \
    --max_steps 15 \
    --num_envs 10 \
    --client_password password
```

**Parallelization Benefits**:

| Configuration | Total Tasks | Time (Single) | Time (Parallel) | Speedup |
|---------------|-------------|---------------|-----------------|---------|
| 1 environment | 369 tasks | ~18 hours | N/A | 1x |
| 10 environments | 369 tasks | N/A | ~2 hours | ~9x |
| 50 environments | 369 tasks | N/A | <1 hour | ~18x |

**Provider Compatibility**:

- **vmware/virtualbox**: Limited parallelization (depends on host resources)
- **docker**: Good parallelization (depends on host CPU/memory)
- **aws**: Excellent parallelization (can launch 50+ client instances)

**Sources**: [OSWorld-main/README.md:155-166](), [OSWorld-main/README.md:98-100]()

## Action Execution Pipeline

The action execution pipeline transforms high-level agent actions into VM commands.

### Action Space Transformation

```mermaid
graph LR
    subgraph "Agent Output"
        agent_action["Agent action<br/>(text or dict)"]
    end
    
    subgraph "Action Space Processing"
        check_space{"action_space?"}
        agent_action --> check_space
        
        check_space -->|"computer_13"| computer13["Structured action dict:<br/>{action_type: 'CLICK',<br/>coordinate: [x, y]}"]
        check_space -->|"pyautogui"| pyautogui["PyAutoGUI command string:<br/>'pyautogui.click(100, 200)'"]
        check_space -->|"claude_computer_use"| claude["Claude format:<br/>{action: 'mouse_move',<br/>coordinate: [x, y]}"]
    end
    
    subgraph "Bug Fixes"
        pyautogui --> fix_bug["_fix_pyautogui_less_than_bug()<br/>Converts '<' to hotkey('shift', ',')"]
        claude --> fix_bug
        computer13 --> no_fix["No preprocessing needed"]
    end
    
    subgraph "Controller Dispatch"
        fix_bug --> exec_python["PythonController.execute_python_command()"]
        no_fix --> exec_action["PythonController.execute_action()"]
    end
    
    subgraph "VM Execution"
        exec_python --> http1["HTTP POST to VM:5000/execute<br/>body: {'code': 'pyautogui.click(...)'}"]
        exec_action --> http2["HTTP POST to VM:5000/execute<br/>body: {'action': {...}}"]
        
        http1 --> vm_exec1["VM: exec(code)"]
        http2 --> vm_exec2["VM: parse & execute action"]
    end
    
    subgraph "Result"
        vm_exec1 --> result["Action executed on desktop"]
        vm_exec2 --> result
    end
```

**Action Space Comparison**:

| Action Space | Format | Example | Use Case |
|--------------|--------|---------|----------|
| `computer_13` | Structured dict | `{"action_type": "CLICK", "coordinate": [x, y]}` | Discrete action set for RL agents |
| `pyautogui` | Python code string | `"pyautogui.click(100, 200)"` | Direct PyAutoGUI commands for flexibility |
| `claude_computer_use` | Claude API format | `{"action": "mouse_move", "coordinate": [x, y]}` | Claude-specific computer use API |
| `autoglm_computer_use` | AutoGLM format | `{"type": "click", "position": [x, y]}` | AutoGLM-specific format |

**Sources**: [OSWorld-main/desktop_env/desktop_env.py:403-419](), [OSWorld-main/desktop_env/desktop_env.py:188]()

### Controller Communication

```mermaid
sequenceDiagram
    participant DesktopEnv
    participant PythonController
    participant HTTP["HTTP Client<br/>(requests)"]
    participant Server["VM HTTP Server<br/>:5000"]
    participant PyAutoGUI

    Note over DesktopEnv,PyAutoGUI: Example: Execute Click Action
    
    DesktopEnv->>DesktopEnv: step("pyautogui.click(500, 300)")
    DesktopEnv->>DesktopEnv: _fix_pyautogui_less_than_bug()
    DesktopEnv->>PythonController: execute_python_command("pyautogui.click(500, 300)")
    
    PythonController->>HTTP: POST http://vm_ip:5000/execute
    Note over PythonController,HTTP: body = {"code": "pyautogui.click(500, 300)"}
    
    HTTP->>Server: HTTP POST /execute
    Server->>Server: Parse request body
    Server->>PyAutoGUI: exec(code) in VM context
    PyAutoGUI->>PyAutoGUI: Click at (500, 300)
    
    PyAutoGUI-->>Server: Execution complete
    Server-->>HTTP: 200 OK + result
    HTTP-->>PythonController: response
    PythonController-->>DesktopEnv: Action executed
```

The `PythonController` communicates with the VM through an HTTP server running on port 5000 inside the VM. This server:
- Receives action commands as HTTP POST requests
- Executes PyAutoGUI commands in the VM's Python environment
- Returns execution results and any errors

**Sources**: [OSWorld-main/desktop_env/desktop_env.py:212]()

## Observation Collection

After each action execution, `_get_obs()` collects observations from the VM:

### Observation Components

```mermaid
graph TB
    get_obs["_get_obs()"]
    
    get_obs --> screenshot["controller.get_screenshot()"]
    get_obs --> check_a11y{"require_a11y_tree?"}
    get_obs --> check_term{"require_terminal?"}
    
    screenshot --> http_screenshot["HTTP GET vm_ip:5000/screenshot"]
    http_screenshot --> png["Returns: PNG image bytes"]
    
    check_a11y -->|True| a11y["controller.get_accessibility_tree()"]
    check_a11y -->|False| none_a11y["None"]
    a11y --> http_a11y["HTTP GET vm_ip:5000/accessibility_tree"]
    http_a11y --> json_tree["Returns: JSON accessibility tree"]
    
    check_term -->|True| terminal["controller.get_terminal_output()"]
    check_term -->|False| none_term["None"]
    terminal --> http_term["HTTP GET vm_ip:5000/terminal"]
    http_term --> text["Returns: Terminal text output"]
    
    png --> construct["Construct observation dict"]
    json_tree --> construct
    none_a11y --> construct
    text --> construct
    none_term --> construct
    
    construct --> add_instruction["Add instruction from task_config"]
    add_instruction --> return_obs["return {<br/>  'screenshot': ...,<br/>  'accessibility_tree': ...,<br/>  'terminal': ...,<br/>  'instruction': ...<br/>}"]
```

**Observation Dictionary Structure**:

```python
{
    "screenshot": np.ndarray,           # RGB image array (H x W x 3)
    "accessibility_tree": dict | None,  # UI element hierarchy with properties
    "terminal": str | None,             # Last N lines of terminal output
    "instruction": str                  # Task instruction text
}
```

**Sources**: [OSWorld-main/desktop_env/desktop_env.py:306-314]()

## Episode Management and State Tracking

The `DesktopEnv` maintains episode state through several counters and flags:

### Episode State Variables

| Variable | Type | Purpose | Reset Timing |
|----------|------|---------|--------------|
| `_traj_no` | int | Trajectory/episode counter | Incremented on each `reset()` |
| `_step_no` | int | Step counter within episode | Reset to 0 on each `reset()` |
| `action_history` | List[Dict] | Record of all actions in episode | Cleared on each `reset()` |
| `is_environment_used` | bool | Tracks if VM state has been modified | Set on `step()` and `setup()` |
| `task_id` | str | Current task identifier | Set on `reset()` with task_config |
| `cache_dir` | str | Task-specific cache directory | Set on `reset()` |
| `instruction` | str | Current task instruction | Set on `reset()` |

### State Tracking Flow

```mermaid
stateDiagram-v2
    [*] --> Initialized: __init__()
    Initialized --> Ready: First reset()
    
    Ready --> Executing: step() called
    Executing --> Executing: step() called
    Executing --> Completed: done=True
    Executing --> MaxSteps: step >= max_steps
    
    Completed --> Evaluating: evaluate()
    MaxSteps --> Evaluating: evaluate()
    
    Evaluating --> Ready: reset() with new task
    Ready --> Ready: reset() with new task
    
    note right of Initialized
        _traj_no = -1
        _step_no = 0
        is_environment_used = False/True
        (depends on provider)
    end note
    
    note right of Ready
        _traj_no += 1
        _step_no = 0
        action_history = []
        is_environment_used = False
        (after snapshot revert)
    end note
    
    note right of Executing
        _step_no += 1
        is_environment_used = True
        action_history.append(action)
    end note
```

**Sources**: [OSWorld-main/desktop_env/desktop_env.py:193-195](), [OSWorld-main/desktop_env/desktop_env.py:247-250](), [OSWorld-main/desktop_env/desktop_env.py:382-386]()

## Error Handling and Retries

The environment implements retry logic for setup failures:

```mermaid
graph TB
    reset_start["reset(task_config)"]
    reset_start --> attempt_0["attempt = 0"]
    attempt_0 --> loop_check{"attempt < MAX_RETRIES?"}
    
    loop_check -->|Yes| revert_check{"is_environment_used?"}
    revert_check -->|Yes| revert["Revert to snapshot & restart emulator"]
    revert_check -->|No| skip_revert["Skip revert (optimization)"]
    
    revert --> proxy_check{"task requires proxy?"}
    skip_revert --> proxy_check
    proxy_check -->|Yes| proxy_setup["setup_controller._proxy_setup()"]
    proxy_check -->|No| setup["setup_controller.setup(config)"]
    proxy_setup --> setup
    
    setup --> success_check{"setup success?"}
    success_check -->|Yes| mark_used["is_environment_used = True"]
    mark_used --> return_obs["return _get_obs()"]
    
    success_check -->|No| log_error["Log error"]
    log_error --> increment["attempt += 1"]
    increment --> sleep["time.sleep(5)"]
    sleep --> loop_check
    
    loop_check -->|No| max_retries["MAX_RETRIES exceeded"]
    max_retries --> partial_setup["Continue with partial setup"]
    partial_setup --> return_obs
```

The `MAX_RETRIES` constant is set to 5, allowing the environment to retry setup operations (file downloads, browser logins, application configurations) up to 5 times before continuing with potentially incomplete setup.

**Sources**: [OSWorld-main/desktop_env/desktop_env.py:22](), [OSWorld-main/desktop_env/desktop_env.py:252-300]()

## Special Actions

OSWorld supports three special actions that control episode flow:

| Action | Behavior | Use Case |
|--------|----------|----------|
| `WAIT` | Pauses for specified duration without executing commands | Agent needs time for UI rendering |
| `FAIL` | Sets `done=True`, `info={"fail": True}` | Agent recognizes task is infeasible or failed |
| `DONE` | Sets `done=True`, `info={"done": True}` | Agent believes task is complete |

These special actions can be returned as strings or as dictionaries with `action_type` field:

```python
# String format
action = "WAIT"

# Dictionary format
action = {"action_type": "DONE"}
```

The `evaluate()` method handles these specially:
- If `evaluator["func"] == "infeasible"` and last action is `FAIL`, returns score 1.0
- If `evaluator["func"] != "infeasible"` and last action is `FAIL`, returns score 0.0
- Otherwise, proceeds with normal evaluation logic

**Sources**: [OSWorld-main/desktop_env/desktop_env.py:393-401](), [OSWorld-main/desktop_env/desktop_env.py:436-443]()

## Result Storage

Task execution results are saved to the configured `result_dir`:

```
results/
├── <task_id_1>/
│   ├── trajectory/
│   │   ├── step_0.png
│   │   ├── step_1.png
│   │   └── ...
│   ├── actions.json
│   ├── score.json
│   └── metadata.json
├── <task_id_2>/
│   └── ...
└── summary.json
```

Each task directory contains:
- **trajectory/**: Screenshots at each step
- **actions.json**: Sequence of actions executed
- **score.json**: Evaluation score and metrics
- **metadata.json**: Task configuration, timestamps, agent info

Use `show_result.py` to analyze results:

```bash
python show_result.py
```

**Sources**: [OSWorld-main/README.md:168-172]()

---

