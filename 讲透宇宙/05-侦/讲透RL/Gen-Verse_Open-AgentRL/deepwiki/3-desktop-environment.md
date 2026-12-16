<!-- source: DeepWiki mcp.deepwiki.com · repo Gen-Verse/Open-AgentRL · page 3 Desktop Environment · fetched 2026-11-13 -->

# Desktop Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [OSWorld-main/desktop_env/__init__.py](OSWorld-main/desktop_env/__init__.py)
- [OSWorld-main/desktop_env/desktop_env.py](OSWorld-main/desktop_env/desktop_env.py)

</details>



The Desktop Environment is the core system that provides a Gymnasium-compatible interface for desktop automation tasks in OSWorld. It abstracts the complexity of VM management, action execution, and task evaluation into a unified environment that agents can interact with using standard reinforcement learning APIs.

For detailed information about specific aspects of the Desktop Environment:
- For the gym-compatible API methods and configuration options, see [DesktopEnv Interface](#3.1)
- For available actions agents can perform, see [Action Space](#3.2)
- For command execution and environment setup, see [Controllers](#3.3)
- For observation data structures, see [Observation Types](#3.4)

## System Purpose

The DesktopEnv class ([desktop_env/desktop_env.py:95-495]()) serves as the primary interface between agents and virtual machine environments. It provides:

- **Gym Interface**: Standard `reset()`, `step()`, `evaluate()`, `close()`, and `render()` methods
- **VM Abstraction**: Provider-agnostic control of VMware, VirtualBox, Docker, and AWS instances
- **Task Management**: Automated environment setup, file downloads, and configuration
- **Evaluation System**: Flexible metric-based assessment of task completion

**Sources**: [desktop_env/desktop_env.py:95-131]()

## DesktopEnv Class Structure

The following diagram shows the main components and methods of the DesktopEnv class:

```mermaid
classDiagram
    class DesktopEnv {
        +String provider_name
        +String path_to_vm
        +String snapshot_name
        +String action_space
        +PythonController controller
        +SetupController setup_controller
        +VMProvider provider
        +VMManager manager
        
        +reset(task_config) Dict
        +step(action, pause) Tuple
        +evaluate() float
        +close() void
        +render(mode) array
        
        -_start_emulator() void
        -_revert_to_snapshot() void
        -_get_obs() Dict
        -_set_task_info(task_config) void
        -_set_evaluator_info(task_config) void
    }
    
    class PythonController {
        +execute_action(action)
        +execute_python_command(command)
        +get_screenshot()
        +get_accessibility_tree()
        +get_terminal_output()
    }
    
    class SetupController {
        +setup(config, use_proxy)
        +reset_cache_dir(cache_dir)
        -_proxy_setup(password)
    }
    
    class VMProvider {
        +start_emulator(path, headless, os_type)
        +stop_emulator(path)
        +revert_to_snapshot(path, snapshot)
        +get_ip_address(path)
    }
    
    class VMManager {
        +get_vm_path(os_type, region, screen_size)
        +add_vm(path, region)
        +delete_vm(path, region)
        +occupy_vm(path, pid, region)
    }
    
    DesktopEnv --> PythonController
    DesktopEnv --> SetupController
    DesktopEnv --> VMProvider
    DesktopEnv --> VMManager
```

**Sources**: [desktop_env/desktop_env.py:95-495]()

## Initialization Flow

The initialization process establishes connections to the VM and sets up controllers:

```mermaid
sequenceDiagram
    participant User
    participant DesktopEnv
    participant create_vm_manager_and_provider
    participant VMProvider
    participant VM
    participant PythonController
    participant SetupController
    
    User->>DesktopEnv: __init__(provider_name, path_to_vm, ...)
    DesktopEnv->>create_vm_manager_and_provider: create_vm_manager_and_provider(provider_name, region, use_proxy=False)
    create_vm_manager_and_provider-->>DesktopEnv: manager, provider
    
    DesktopEnv->>DesktopEnv: _start_emulator()
    DesktopEnv->>VMProvider: start_emulator(path_to_vm, headless, os_type)
    VMProvider->>VM: Power on VM
    VM-->>VMProvider: VM running
    
    DesktopEnv->>VMProvider: get_ip_address(path_to_vm)
    VMProvider-->>DesktopEnv: vm_ip:server_port:chromium_port:vnc_port:vlc_port
    
    DesktopEnv->>PythonController: new(vm_ip, server_port)
    PythonController-->>DesktopEnv: controller
    
    DesktopEnv->>SetupController: new(vm_ip, server_port, chromium_port, ...)
    SetupController-->>DesktopEnv: setup_controller
    
    DesktopEnv-->>User: DesktopEnv instance
```

**Sources**: [desktop_env/desktop_env.py:99-221]()

## Configuration Parameters

The DesktopEnv class accepts multiple configuration parameters during initialization:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `provider_name` | str | `"vmware"` | VM provider: `"vmware"`, `"virtualbox"`, `"docker"`, `"aws"` |
| `region` | str | None | Cloud region for AWS/GCP/Azure providers |
| `path_to_vm` | str | None | Path to VM file (`.vmx` for VMware, VM ID for Docker/AWS) |
| `snapshot_name` | str | `"init_state"` | Snapshot to revert to on reset |
| `action_space` | str | `"pyautogui"` | Action format: `"pyautogui"`, `"computer_13"`, `"claude_computer_use"`, `"autoglm_computer_use"` |
| `cache_dir` | str | `"cache"` | Directory for task-related file caching |
| `screen_size` | Tuple[int] | `(1920, 1080)` | VM screen resolution (width, height) |
| `headless` | bool | False | Run VM without GUI |
| `require_a11y_tree` | bool | True | Include accessibility tree in observations |
| `require_terminal` | bool | False | Include terminal output in observations |
| `os_type` | str | `"Ubuntu"` | Operating system type |
| `enable_proxy` | bool | False | Enable proxy support for network tasks |
| `client_password` | str | `""` | VM user password (auto-set for AWS) |

**Sources**: [desktop_env/desktop_env.py:99-142]()

## Task Execution Lifecycle

The complete task execution lifecycle follows this pattern:

```mermaid
stateDiagram-v2
    [*] --> Initialized: DesktopEnv.__init__()
    Initialized --> Ready: reset(task_config)
    
    state Ready {
        [*] --> CheckEnvironmentUsed
        CheckEnvironmentUsed --> RevertSnapshot: is_environment_used=True
        CheckEnvironmentUsed --> SkipRevert: is_environment_used=False
        RevertSnapshot --> StartEmulator
        SkipRevert --> SetupTask
        StartEmulator --> SetupTask
        SetupTask --> ProxySetup: task.proxy=True
        SetupTask --> FileDownloads: task.proxy=False
        ProxySetup --> FileDownloads
        FileDownloads --> ApplicationLogin
        ApplicationLogin --> GetObservation
        GetObservation --> [*]
    }
    
    Ready --> Executing: step(action)
    
    state Executing {
        [*] --> ExecuteAction
        ExecuteAction --> PauseWait
        PauseWait --> CaptureObservation
        CaptureObservation --> CheckDone
        CheckDone --> [*]: return obs, reward, done, info
    }
    
    Executing --> Ready: done=False
    Executing --> Evaluating: done=True
    
    state Evaluating {
        [*] --> RunPostconfig
        RunPostconfig --> GetResultState
        GetResultState --> GetExpectedState
        GetExpectedState --> CompareMetrics
        CompareMetrics --> [*]: return score
    }
    
    Evaluating --> Ready: reset()
    Ready --> [*]: close()
```

**Sources**: [desktop_env/desktop_env.py:242-304](), [desktop_env/desktop_env.py:381-423](), [desktop_env/desktop_env.py:425-488]()

## Core Components

### VM Provider and Manager

The DesktopEnv delegates VM lifecycle management to provider-specific implementations:

```mermaid
graph TB
    DesktopEnv["DesktopEnv<br/>(desktop_env.py:95)"]
    
    create_vm_func["create_vm_manager_and_provider()<br/>(providers/__init__.py)"]
    
    manager["VMManager<br/>Tracks available VMs"]
    
    subgraph "Provider Implementations"
        vmware["VMwareProvider<br/>(providers/vmware/)"]
        vbox["VirtualBoxProvider<br/>(providers/virtualbox/)"]
        docker["DockerProvider<br/>(providers/docker/)"]
        aws["AWSProvider<br/>(providers/aws/)"]
    end
    
    DesktopEnv -->|"calls"| create_vm_func
    create_vm_func -->|"returns"| manager
    create_vm_func -->|"returns"| vmware
    create_vm_func -->|"returns"| vbox
    create_vm_func -->|"returns"| docker
    create_vm_func -->|"returns"| aws
    
    DesktopEnv -.->|"self.manager"| manager
    DesktopEnv -.->|"self.provider"| vmware
    DesktopEnv -.->|"self.provider"| vbox
    DesktopEnv -.->|"self.provider"| docker
    DesktopEnv -.->|"self.provider"| aws
```

**Sources**: [desktop_env/desktop_env.py:154](), [desktop_env/desktop_env.py:198-221]()

### Controllers

Two controller types handle different aspects of VM interaction:

```mermaid
graph LR
    DesktopEnv["DesktopEnv"]
    
    subgraph "Controllers"
        PythonController["PythonController<br/>(controllers/python.py)"]
        SetupController["SetupController<br/>(controllers/setup.py)"]
    end
    
    subgraph "PythonController Responsibilities"
        exec_action["execute_action()"]
        exec_python["execute_python_command()"]
        get_screenshot["get_screenshot()"]
        get_a11y["get_accessibility_tree()"]
        get_terminal["get_terminal_output()"]
    end
    
    subgraph "SetupController Responsibilities"
        setup["setup(config, use_proxy)"]
        proxy_setup["_proxy_setup()"]
        reset_cache["reset_cache_dir()"]
    end
    
    DesktopEnv -->|"self.controller"| PythonController
    DesktopEnv -->|"self.setup_controller"| SetupController
    
    PythonController --> exec_action
    PythonController --> exec_python
    PythonController --> get_screenshot
    PythonController --> get_a11y
    PythonController --> get_terminal
    
    SetupController --> setup
    SetupController --> proxy_setup
    SetupController --> reset_cache
```

**Sources**: [desktop_env/desktop_env.py:212-213]()

### Evaluators

The evaluation system uses a modular architecture with metrics and getters:

```mermaid
graph TB
    DesktopEnv["DesktopEnv.evaluate()<br/>(desktop_env.py:425)"]
    
    subgraph "Evaluator Configuration"
        task_config["task_config['evaluator']"]
        func["func: metric function name(s)"]
        result_cfg["result: getter config(s)"]
        expected_cfg["expected: getter config(s)"]
        options["options: metric parameters"]
        conj["conj: 'and'/'or' for multiple metrics"]
    end
    
    subgraph "Runtime Objects"
        metric["self.metric<br/>Metric function(s)"]
        result_getter["self.result_getter<br/>Getter function(s)"]
        expected_getter["self.expected_getter<br/>Getter function(s)"]
        metric_options["self.metric_options<br/>Metric parameters"]
    end
    
    subgraph "Evaluation Modules"
        metrics_module["metrics module<br/>(evaluators/metrics.py)"]
        getters_module["getters module<br/>(evaluators/getters/)"]
    end
    
    task_config --> func
    task_config --> result_cfg
    task_config --> expected_cfg
    task_config --> options
    task_config --> conj
    
    func -->|"getattr(metrics, func)"| metrics_module
    result_cfg -->|"getattr(getters, 'get_'+type)"| getters_module
    expected_cfg -->|"getattr(getters, 'get_'+type)"| getters_module
    
    metrics_module --> metric
    getters_module --> result_getter
    getters_module --> expected_getter
    options --> metric_options
    
    DesktopEnv --> metric
    DesktopEnv --> result_getter
    DesktopEnv --> expected_getter
    DesktopEnv --> metric_options
```

**Sources**: [desktop_env/desktop_env.py:334-379](), [desktop_env/desktop_env.py:425-488]()

## Environment State Management

The DesktopEnv tracks whether the environment has been modified to optimize snapshot operations:

```mermaid
stateDiagram-v2
    [*] --> DetermineInitialState
    
    DetermineInitialState --> Used: provider in {vmware, virtualbox}
    DetermineInitialState --> Unused: provider in {docker, aws, gcp, azure}
    
    Used --> CheckReset: reset() called
    Unused --> CheckReset: reset() called
    
    state CheckReset {
        [*] --> RevertRequired: is_environment_used=True
        [*] --> SkipRevert: is_environment_used=False
        
        RevertRequired --> ExecuteRevert
        ExecuteRevert --> SetUnused: is_environment_used=False
        
        SkipRevert --> SetupTask
        SetUnused --> SetupTask
        
        SetupTask --> MarkUsed: config not empty
        SetupTask --> StayUnused: config empty
    }
    
    CheckReset --> StepCalled: reset complete
    
    StepCalled --> MarkUsedOnStep: step() called
    MarkUsedOnStep --> Used: is_environment_used=True
    
    Used --> [*]: close()
```

The optimization logic:
- **Cloud providers** (Docker, AWS): Start clean, only revert if `is_environment_used=True`
- **Desktop providers** (VMware, VirtualBox): Start dirty, always revert on first reset

**Sources**: [desktop_env/desktop_env.py:161-167](), [desktop_env/desktop_env.py:267-276](), [desktop_env/desktop_env.py:386]()

## Proxy Configuration

Tasks requiring network access can optionally use proxy servers:

```mermaid
flowchart TD
    reset["reset(task_config)"]
    
    check_system["enable_proxy<br/>system-level flag"]
    check_task["task_config.proxy<br/>task-level requirement"]
    
    decide{"enable_proxy AND<br/>task_config.proxy"}
    
    update_flag["current_use_proxy = True"]
    skip_proxy["current_use_proxy = False<br/>(log warning if task requires)"]
    
    proxy_setup["setup_controller._proxy_setup()"]
    regular_setup["setup_controller.setup()"]
    
    reset --> check_system
    reset --> check_task
    check_system --> decide
    check_task --> decide
    
    decide -->|"Yes"| update_flag
    decide -->|"No"| skip_proxy
    
    update_flag --> proxy_setup
    skip_proxy --> regular_setup
    proxy_setup --> regular_setup
```

Key implementation details:
- System-level: `enable_proxy` parameter in `__init__()` ([desktop_env/desktop_env.py:134]())
- Task-level: `task_config["proxy"]` flag in task JSON
- Both must be True for proxy to activate ([desktop_env/desktop_env.py:259-261]())
- Proxy setup modifies network configuration before task setup ([desktop_env/desktop_env.py:279-281]())

**Sources**: [desktop_env/desktop_env.py:112](), [desktop_env/desktop_env.py:134](), [desktop_env/desktop_env.py:259-285]()

## Port Configuration

The DesktopEnv communicates with the VM through multiple ports for different services:

| Port | Default | Service | Purpose |
|------|---------|---------|---------|
| `server_port` | 5000 | HTTP Server | Command execution, file operations |
| `chromium_port` | 9222 | Chrome DevTools Protocol | Browser automation, state inspection |
| `vnc_port` | 8006 | VNC Server | Remote desktop access |
| `vlc_port` | 8080 | VLC HTTP Interface | Media player control |

For Docker providers, these ports are dynamically assigned and parsed from the VM IP string ([desktop_env/desktop_env.py:207-211]()):

```python
vm_ip_ports = self.provider.get_ip_address(self.path_to_vm).split(':')
self.vm_ip = vm_ip_ports[0]
if len(vm_ip_ports) > 1:
    self.server_port = int(vm_ip_ports[1])
    self.chromium_port = int(vm_ip_ports[2])
    self.vnc_port = int(vm_ip_ports[3])
    self.vlc_port = int(vm_ip_ports[4])
```

**Sources**: [desktop_env/desktop_env.py:147-151](), [desktop_env/desktop_env.py:204-211]()

## Action Space Conversion

The DesktopEnv supports multiple action space formats through a bug-fixing layer:

```mermaid
graph LR
    agent["Agent Action"]
    
    check_space{"action_space"}
    
    computer_13["computer_13<br/>Structured format"]
    pyautogui_format["pyautogui/claude_computer_use<br/>Python command strings"]
    
    fix_bug["_fix_pyautogui_less_than_bug()<br/>(desktop_env.py:26-92)"]
    
    execute_action["controller.execute_action()"]
    execute_python["controller.execute_python_command()"]
    
    agent --> check_space
    
    check_space -->|"computer_13"| computer_13
    check_space -->|"pyautogui"| pyautogui_format
    check_space -->|"claude_computer_use"| pyautogui_format
    
    computer_13 --> execute_action
    pyautogui_format --> fix_bug
    fix_bug --> execute_python
```

The `_fix_pyautogui_less_than_bug()` function addresses a known PyAutoGUI issue where the `<` character is incorrectly typed as `>`. It converts:
- `pyautogui.press('<')` → `pyautogui.hotkey("shift", ",")`
- `pyautogui.typewrite('a<b')` → `pyautogui.typewrite('a'); pyautogui.hotkey("shift", ","); pyautogui.typewrite('b')`

**Sources**: [desktop_env/desktop_env.py:26-92](), [desktop_env/desktop_env.py:188](), [desktop_env/desktop_env.py:403-418]()

## Observation Structure

The `_get_obs()` method returns a dictionary with multiple observation types:

```python
{
    "screenshot": np.ndarray,          # Always included
    "accessibility_tree": dict | None,  # If require_a11y_tree=True
    "terminal": str | None,             # If require_terminal=True
    "instruction": str                  # Current task instruction
}
```

**Sources**: [desktop_env/desktop_env.py:306-314]()

## Error Handling and Retries

The reset method implements retry logic for robust environment setup:

```mermaid
flowchart TD
    reset_start["reset(task_config)"]
    init_retry["attempt = 0"]
    
    retry_loop{"attempt < MAX_RETRIES<br/>(5)"}
    
    revert["Revert to snapshot"]
    start_emu["Start emulator"]
    setup["setup_controller.setup()"]
    
    check_success{"setup success?"}
    
    mark_used["is_environment_used = True"]
    return_obs["Return observation"]
    
    log_error["Log error"]
    sleep["Sleep 5 seconds"]
    increment["attempt++"]
    
    reset_start --> init_retry
    init_retry --> retry_loop
    
    retry_loop -->|"Yes"| revert
    retry_loop -->|"No"| return_obs
    
    revert --> start_emu
    start_emu --> setup
    setup --> check_success
    
    check_success -->|"True"| mark_used
    mark_used --> return_obs
    
    check_success -->|"False"| log_error
    log_error --> sleep
    sleep --> increment
    increment --> retry_loop
```

**Sources**: [desktop_env/desktop_env.py:22](), [desktop_env/desktop_env.py:252-301]()

---

