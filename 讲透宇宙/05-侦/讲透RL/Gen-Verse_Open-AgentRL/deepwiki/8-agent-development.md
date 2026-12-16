<!-- source: DeepWiki mcp.deepwiki.com · repo Gen-Verse/Open-AgentRL · page 8 Agent Development · fetched 2026-11-13 -->

# Agent Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [OSWorld-main/README.md](OSWorld-main/README.md)
- [OSWorld-main/desktop_env/desktop_env.py](OSWorld-main/desktop_env/desktop_env.py)

</details>



## Purpose and Scope

This document guides developers through implementing custom agents for OSWorld benchmark tasks. It covers the agent interface requirements, action space selection, and integration with the OSWorld execution framework. For details on the environment interface that agents interact with, see [Desktop Environment](#3). For information on running large-scale evaluations of your agent, see [AWS Public Evaluation](#7).

---

## Agent-Environment Interaction Model

OSWorld follows the standard reinforcement learning paradigm where agents interact with the `DesktopEnv` environment through a gym-compatible interface. The interaction follows this lifecycle:

```mermaid
sequenceDiagram
    participant Agent
    participant DesktopEnv
    participant Controller
    participant VM
    
    Agent->>DesktopEnv: reset(task_config)
    DesktopEnv->>VM: Revert snapshot & setup
    VM-->>DesktopEnv: observation
    DesktopEnv-->>Agent: observation
    
    loop Until done or max_steps
        Agent->>Agent: Process observation
        Agent->>Agent: Generate action
        Agent->>DesktopEnv: step(action)
        DesktopEnv->>Controller: Execute action
        Controller->>VM: Perform desktop operation
        VM-->>Controller: New state
        Controller-->>DesktopEnv: observation
        DesktopEnv-->>Agent: observation, reward, done, info
    end
    
    Agent->>DesktopEnv: evaluate()
    DesktopEnv-->>Agent: score (0.0-1.0)
```

**Sources:** [OSWorld-main/desktop_env/desktop_env.py:242-304](), [OSWorld-main/desktop_env/desktop_env.py:381-423](), [OSWorld-main/desktop_env/desktop_env.py:425-488]()

---

## Observation Space

Agents receive observations containing the current state of the desktop environment. The observation structure is defined in `DesktopEnv._get_obs()`:

| Field | Type | Description | Configuration |
|-------|------|-------------|---------------|
| `screenshot` | PIL.Image / np.ndarray | Screenshot of the VM desktop | Always included |
| `accessibility_tree` | str / dict | Accessibility tree (a11y) of GUI elements | Controlled by `require_a11y_tree` |
| `terminal` | str | Terminal output (for CLI tasks) | Controlled by `require_terminal` |
| `instruction` | str | Natural language task instruction | Always included |

The observation configuration is set during `DesktopEnv` initialization:

```python
env = DesktopEnv(
    provider_name="vmware",
    path_to_vm="Ubuntu/Ubuntu.vmx",
    require_a11y_tree=True,   # Enable accessibility tree
    require_terminal=False,    # Disable terminal output
    # ... other parameters
)
```

**Sources:** [OSWorld-main/desktop_env/desktop_env.py:306-314](), [OSWorld-main/desktop_env/desktop_env.py:99-114]()

---

## Action Space Types

OSWorld supports four action space formats, each with different characteristics suited for different agent architectures:

```mermaid
graph TD
    ActionSpace["Action Space Selection"]
    
    ActionSpace --> PyAutoGUI["pyautogui"]
    ActionSpace --> Computer13["computer_13"]
    ActionSpace --> ClaudeUse["claude_computer_use"]
    ActionSpace --> AutoGLM["autoglm_computer_use"]
    
    PyAutoGUI --> PyAutoGUIDesc["Python code strings<br/>e.g., 'pyautogui.click(100, 200)'"]
    Computer13 --> Computer13Desc["Structured actions<br/>13 discrete action types"]
    ClaudeUse --> ClaudeUseDesc["Claude-compatible format<br/>Similar to pyautogui"]
    AutoGLM --> AutoGLMDesc["AutoGLM-compatible format<br/>Specialized for AutoGLM agents"]
    
    PyAutoGUIDesc --> Execution["DesktopEnv.step()"]
    Computer13Desc --> Execution
    ClaudeUseDesc --> Execution
    AutoGLMDesc --> Execution
    
    Execution --> Controller["PythonController.execute_action()<br/>or execute_python_command()"]
```

### Action Space Comparison

| Action Space | Format | Execution Method | Use Case |
|--------------|--------|------------------|----------|
| `pyautogui` | Python code strings | `execute_python_command()` | LLM agents that generate code |
| `computer_13` | Structured dict | `execute_action()` | Agents with discrete action sets |
| `claude_computer_use` | Python code strings | `execute_python_command()` | Anthropic Claude agents |
| `autoglm_computer_use` | Specialized format | `execute_python_command()` | AutoGLM model agents |

The action space is specified during environment initialization:

```python
env = DesktopEnv(
    action_space="pyautogui",  # or "computer_13", "claude_computer_use", "autoglm_computer_use"
    # ... other parameters
)
```

**Sources:** [OSWorld-main/desktop_env/desktop_env.py:188-189](), [OSWorld-main/desktop_env/desktop_env.py:403-419](), [OSWorld-main/README.md:129-172]()

---

## Action Execution Flow

The execution flow differs based on the selected action space:

```mermaid
graph TB
    StepCall["agent calls env.step(action)"]
    
    StepCall --> CheckSpecial{"Is action in<br/>['WAIT', 'FAIL', 'DONE']?"}
    
    CheckSpecial -->|Yes| HandleSpecial["Handle special action:<br/>- WAIT: sleep(pause)<br/>- FAIL: set done=True, info={'fail': True}<br/>- DONE: set done=True, info={'done': True}"]
    
    CheckSpecial -->|No| CheckActionSpace{"Check action_space"}
    
    CheckActionSpace -->|"computer_13"| ExecuteAction["controller.execute_action(action)"]
    
    CheckActionSpace -->|"pyautogui" or<br/>"claude_computer_use"| CheckType{"action type?"}
    
    CheckType -->|str| FixBug["_fix_pyautogui_less_than_bug(action)"]
    CheckType -->|dict| FixBugDict["_fix_pyautogui_less_than_bug(action['command'])"]
    
    FixBug --> ExecutePython["controller.execute_python_command(fixed_command)"]
    FixBugDict --> ExecutePython
    
    HandleSpecial --> Sleep["time.sleep(pause)"]
    ExecuteAction --> Sleep
    ExecutePython --> Sleep
    
    Sleep --> GetObs["observation = _get_obs()"]
    GetObs --> Return["return observation, reward, done, info"]
```

**Important:** The `_fix_pyautogui_less_than_bug()` function automatically fixes a known PyAutoGUI issue where typing '<' produces '>' instead. This fix is applied transparently to all `pyautogui` and `claude_computer_use` actions.

**Sources:** [OSWorld-main/desktop_env/desktop_env.py:381-423](), [OSWorld-main/desktop_env/desktop_env.py:26-92]()

---

## Agent Interface Requirements

While OSWorld does not enforce a strict abstract base class for agents, the execution scripts (`run.py` and `run_multienv.py`) expect agents to follow a specific interface pattern. Agents must implement the following:

### Required Methods

```python
class CustomAgent:
    def __init__(self, *args, **kwargs):
        """Initialize agent with model configuration, API keys, etc."""
        pass
    
    def predict(self, instruction: str, obs: Dict[str, Any]) -> Union[str, Dict[str, Any]]:
        """
        Generate next action based on instruction and current observation.
        
        Args:
            instruction: Natural language task instruction
            obs: Observation dict containing screenshot, accessibility_tree, terminal, instruction
            
        Returns:
            Action in the format compatible with the configured action_space:
            - For pyautogui/claude_computer_use: str (Python code) or dict with 'command' key
            - For computer_13: dict with action structure
            - Special actions: 'WAIT', 'FAIL', 'DONE' strings
        """
        pass
    
    def reset(self, *args, **kwargs):
        """Reset agent state for new task (e.g., clear conversation history)."""
        pass
```

### Integration with Execution Scripts

The execution scripts instantiate and run agents as follows:

```python
# Example from run.py pattern
from mm_agents.your_agent import YourAgent

agent = YourAgent(
    model_name="gpt-4o",
    action_space="pyautogui",
    observation_type="screenshot",
    max_tokens=1500
)

env = DesktopEnv(
    provider_name="vmware",
    path_to_vm="Ubuntu/Ubuntu.vmx",
    action_space="pyautogui",
    # ...
)

obs = env.reset(task_config)

for step in range(max_steps):
    action = agent.predict(instruction=obs['instruction'], obs=obs)
    obs, reward, done, info = env.step(action)
    
    if done:
        break

score = env.evaluate()
```

**Sources:** [OSWorld-main/README.md:129-178](), [OSWorld-main/README.md:176-178]()

---

## Baseline Agent Examples

OSWorld includes baseline agent implementations in the `mm_agents/` directory. These serve as reference implementations:

| Agent Type | Model | Action Space | Key Features |
|------------|-------|--------------|--------------|
| GPT-4o baseline | OpenAI GPT-4o | `pyautogui` | Screenshot-based, generates Python code |
| Claude baseline | Anthropic Claude | `claude_computer_use` | Computer use optimized |
| AutoGLM baseline | AutoGLM | `autoglm_computer_use` | Specialized for AutoGLM architecture |

### Example: GPT-4o Agent Configuration

```bash
# Set API credentials
export OPENAI_API_KEY='your-api-key'
export OPENAI_BASE_URL='https://api.openai.com'  # Optional

# Run with screenshot observation
python run_multienv.py \
    --provider_name vmware \
    --headless \
    --observation_type screenshot \
    --model gpt-4o \
    --sleep_after_execution 3 \
    --max_steps 15 \
    --num_envs 10
```

**Sources:** [OSWorld-main/README.md:129-172](), [OSWorld-main/README.md:120-127]()

---

## Action Space Details

### PyAutoGUI Action Space

The `pyautogui` action space accepts Python code strings that use the PyAutoGUI library. Agents generate code that will be executed in the VM environment.

**Example actions:**
```python
# Click at coordinates
"pyautogui.click(500, 300)"

# Type text
"pyautogui.typewrite('Hello World')"

# Keyboard shortcuts
"pyautogui.hotkey('ctrl', 'c')"

# Mouse drag
"pyautogui.drag(100, 0, duration=0.5)"

# Move mouse
"pyautogui.moveTo(800, 400)"
```

**Special consideration:** The '<' character bug is automatically fixed by `_fix_pyautogui_less_than_bug()`, converting '<' to `hotkey("shift", ",")` calls.

**Sources:** [OSWorld-main/desktop_env/desktop_env.py:406-419](), [OSWorld-main/desktop_env/desktop_env.py:26-92]()

### Computer_13 Action Space

The `computer_13` action space uses structured dictionary actions representing 13 discrete action types. This is executed via `controller.execute_action()`.

**Example action structure:**
```python
{
    "action_type": "CLICK",
    "x": 500,
    "y": 300
}
```

**Sources:** [OSWorld-main/desktop_env/desktop_env.py:403-405]()

### Special Actions

All action spaces support three special string actions:

| Action | Behavior | Use Case |
|--------|----------|----------|
| `'WAIT'` | Sleep for `pause` seconds (default 2s) | Wait for UI updates or network requests |
| `'FAIL'` | Mark task as failed, terminate episode | Agent determines task is infeasible |
| `'DONE'` | Mark task as complete, terminate episode | Agent believes task is finished |

These actions are handled before action space-specific execution logic.

**Sources:** [OSWorld-main/desktop_env/desktop_env.py:393-401]()

---

## Implementation Checklist

When implementing a custom agent for OSWorld, ensure the following:

### 1. Interface Implementation
- [ ] Implement `__init__()` with necessary configuration parameters
- [ ] Implement `predict(instruction, obs)` returning actions in correct format
- [ ] Implement `reset()` to clear agent state between tasks
- [ ] Handle all observation types (screenshot, accessibility_tree, terminal, instruction)

### 2. Action Space Compatibility
- [ ] Choose appropriate action space for your agent architecture
- [ ] Generate actions in the correct format for chosen action space
- [ ] Handle special actions ('WAIT', 'FAIL', 'DONE') appropriately
- [ ] For `pyautogui` actions: ensure valid Python code syntax

### 3. Error Handling
- [ ] Handle environment failures gracefully
- [ ] Implement timeouts and retry logic if needed
- [ ] Log errors and unexpected states for debugging
- [ ] Handle API rate limits for LLM-based agents

### 4. State Management
- [ ] Maintain conversation/action history if needed
- [ ] Clear state properly in `reset()` method
- [ ] Handle multi-step reasoning across observations
- [ ] Track task completion status

### 5. Integration Testing
- [ ] Test with single environment execution (`run.py` pattern)
- [ ] Test with parallel execution (`run_multienv.py` pattern)
- [ ] Verify action execution on actual VM
- [ ] Test evaluation scoring with sample tasks

**Sources:** [OSWorld-main/README.md:174-178]()

---

## Environment Configuration for Agents

Agents should be aware of the following `DesktopEnv` configuration options that affect behavior:

### Key Configuration Parameters

```python
env = DesktopEnv(
    # VM Provider Configuration
    provider_name="vmware",           # "vmware", "virtualbox", "docker", "aws"
    path_to_vm="Ubuntu/Ubuntu.vmx",   # Path to VM or VM identifier
    snapshot_name="init_state",       # Snapshot to revert to
    
    # Action Space Configuration
    action_space="pyautogui",         # Action format expected by agent
    
    # Observation Configuration
    require_a11y_tree=True,           # Include accessibility tree in obs
    require_terminal=False,           # Include terminal output in obs
    
    # Display Configuration
    screen_size=(1920, 1080),         # VM screen resolution
    headless=False,                   # Run VM without GUI
    
    # System Configuration
    os_type="Ubuntu",                 # "Ubuntu" or "Windows"
    enable_proxy=False,               # Enable proxy for network tasks
    client_password="password",       # VM user password
)
```

### Password Configuration

The VM password must be provided for certain tasks that require sudo privileges. Default passwords:

| Provider | Default Password |
|----------|------------------|
| `vmware`, `virtualbox`, `docker` | `password` |
| `aws` | `osworld-public-evaluation` |

Some agents may need the password to perform privileged operations. Pass it to both `DesktopEnv` and the agent if supported:

```python
client_password = "password"

env = DesktopEnv(client_password=client_password, ...)
agent = CustomAgent(client_password=client_password, ...)
```

**Sources:** [OSWorld-main/desktop_env/desktop_env.py:99-142](), [OSWorld-main/README.md:188-193]()

---

## Debugging and Testing

### VNC Access for Visual Debugging

During agent development, visual observation of agent actions is crucial. Enable VNC access:

```python
env = DesktopEnv(
    provider_name="vmware",
    headless=False,  # Disable headless mode for VNC access
    # ...
)
```

For AWS deployments, VNC is available on port 5910 for direct observation of agent execution.

### Logging

OSWorld uses Python's `logging` module. Configure logging level to debug agent-environment interactions:

```python
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("desktopenv.env")
```

The environment logs:
- VM operations (reset, snapshot revert, start/stop)
- Action execution details
- Setup operations
- Evaluation results

**Sources:** [OSWorld-main/desktop_env/desktop_env.py:17](), [OSWorld-main/PUBLIC_EVALUATION_GUIDELINE.md]()

### Single-Task Testing

Test agents on individual tasks before running full evaluations:

```python
# Test specific task
task_config = {
    "id": "task_001",
    "instruction": "Open Firefox and navigate to google.com",
    "config": [...],
    "evaluator": {...}
}

env = DesktopEnv(...)
agent = CustomAgent(...)

obs = env.reset(task_config)
for step in range(15):
    action = agent.predict(obs['instruction'], obs)
    obs, reward, done, info = env.step(action)
    if done:
        break

score = env.evaluate()
print(f"Task score: {score}")
```

**Sources:** [OSWorld-main/desktop_env/desktop_env.py:242-304](), [OSWorld-main/desktop_env/desktop_env.py:425-488]()

---

## Advanced: Custom Action Spaces

To implement a custom action space:

1. **Add action space identifier** to the assertion in `DesktopEnv.__init__()`:
   ```python
   assert action_space in ["computer_13", "pyautogui", "claude_computer_use", "autoglm_computer_use", "custom_space"]
   ```

2. **Add execution logic** in `DesktopEnv.step()`:
   ```python
   elif self.action_space == "custom_space":
       # Custom action execution logic
       self.controller.custom_execute(action)
   ```

3. **Implement controller method** in `PythonController` if needed:
   ```python
   def custom_execute(self, action):
       # Parse custom action format
       # Execute on VM
       pass
   ```

This requires modifying the core OSWorld codebase and is typically only needed for specialized agent architectures.

**Sources:** [OSWorld-main/desktop_env/desktop_env.py:188-189](), [OSWorld-main/desktop_env/desktop_env.py:403-419]()

---

## Next Steps

- **8.1 Agent Interface**: Detailed documentation of the agent interface contract
- **8.2 Baseline Agents**: In-depth analysis of included baseline agent implementations
- **8.3 Action Spaces**: Complete reference for all action space formats and their usage

For executing agents at scale, see [Parallel Execution](#4.3) and [AWS Public Evaluation](#7).

---

