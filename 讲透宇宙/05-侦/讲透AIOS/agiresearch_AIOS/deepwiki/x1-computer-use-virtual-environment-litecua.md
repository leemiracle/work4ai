<!-- source: DeepWiki mcp.deepwiki.com · repo agiresearch/AIOS · extra page Computer-Use Virtual Environment (LiteCUA) · fetched 2026-11-16 -->

# Computer-Use Virtual Environment (LiteCUA)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aios/tool/__init__.py](aios/tool/__init__.py)
- [aios/tool/mcp_server.py](aios/tool/mcp_server.py)
- [aios/tool/virtual_env/__init__.py](aios/tool/virtual_env/__init__.py)
- [aios/tool/virtual_env/accessibility_tree_wrap/__init__.py](aios/tool/virtual_env/accessibility_tree_wrap/__init__.py)
- [aios/tool/virtual_env/accessibility_tree_wrap/heuristic_retrieve.py](aios/tool/virtual_env/accessibility_tree_wrap/heuristic_retrieve.py)
- [aios/tool/virtual_env/accessibility_tree_wrap/relevant_retrieve.py](aios/tool/virtual_env/accessibility_tree_wrap/relevant_retrieve.py)
- [aios/tool/virtual_env/controllers/__init__.py](aios/tool/virtual_env/controllers/__init__.py)
- [aios/tool/virtual_env/controllers/python.py](aios/tool/virtual_env/controllers/python.py)
- [aios/tool/virtual_env/controllers/setup.py](aios/tool/virtual_env/controllers/setup.py)
- [aios/tool/virtual_env/desktop_env.py](aios/tool/virtual_env/desktop_env.py)
- [aios/tool/virtual_env/providers/README.md](aios/tool/virtual_env/providers/README.md)

</details>



The Computer-Use Virtual Environment (LiteCUA) provides a standardized interface for AI agents to interact with desktop operating systems. It abstracts complex virtualization management into a Gymnasium-compatible interface, allowing agents to perform GUI automation, terminal operations, and file manipulations across various platforms and virtualization backends.

## Architecture Overview

LiteCUA is built around the `DesktopEnv` class, which serves as the primary interface for agent interaction. It coordinates between virtualization providers, system controllers, and an Model Context Protocol (MCP) bridge to expose computer-use capabilities as tools.

### Component Relationship Diagram

The following diagram illustrates how the natural language space (agent instructions) bridges to code entities via the `DesktopEnv` and `PythonController`.

"LiteCUA Architecture"
```mermaid
graph TD
    subgraph "Natural Language Space"
        [Agent_Instruction] --> [Tool_Call]
    end

    subgraph "AIOS Kernel Space"
        [Tool_Call] --> [MCPServerBridge]
        [MCPServerBridge] -- "mcp.tool" --> [mcp_server.py]
    end

    subgraph "LiteCUA Execution Space"
        [mcp_server.py] -- "execute_command" --> [DesktopEnv]
        [DesktopEnv] -- "Python_Code" --> [PythonController]
        [PythonController] -- "HTTP_POST /execute" --> [VM_Agent_Server]
        
        subgraph "Virtualization Providers"
            [DesktopEnv] -- "start_emulator" --> [VMwareProvider]
            [DesktopEnv] -- "start_emulator" --> [DockerProvider]
            [DesktopEnv] -- "start_emulator" --> [CloudProviders]
        end
    end

    subgraph "Guest OS (VM/Container)"
        [VM_Agent_Server] -- "pyautogui" --> [GUI_Actions]
        [VM_Agent_Server] -- "subprocess" --> [Terminal_Actions]
    end
```
**Sources:** [aios/tool/mcp_server.py:16-117](), [aios/tool/virtual_env/desktop_env.py:22-109](), [aios/tool/virtual_env/controllers/python.py:112-144]()

## DesktopEnv Gym Interface

The `DesktopEnv` class implements the `gym.Env` interface, providing a lifecycle for desktop automation tasks.

### Key Lifecycle Methods
- `__init__`: Initializes the VM manager and provider (VMware, VirtualBox, Docker, AWS, Azure, GCP) [aios/tool/virtual_env/desktop_env.py:27-96]().
- `reset()`: Reverts the VM to a specific snapshot (default `init_state`), starts the emulator, and performs task-specific setup via the `SetupController` [aios/tool/virtual_env/desktop_env.py:131-154]().
- `_get_obs()`: Captures the current state of the environment, including screenshots, accessibility trees, and terminal output [aios/tool/virtual_env/desktop_env.py:159-167]().
- `close()`: Stops the emulator and releases virtualization resources [aios/tool/virtual_env/desktop_env.py:127-129]().

**Sources:** [aios/tool/virtual_env/desktop_env.py:22-167]()

## VM Providers and Controllers

LiteCUA supports a wide range of virtualization backends through a provider abstraction layer.

### Virtualization Providers
The environment uses `create_vm_manager_and_provider` to instantiate the appropriate backend [aios/tool/virtual_env/desktop_env.py:63-63](). Supported providers include:
- **Local:** VMware, VirtualBox, Docker.
- **Cloud:** AWS, Azure, GCP.

### System Controllers
Two primary controllers manage the internal state of the guest OS:
1.  **PythonController**: Handles runtime execution. It communicates with an HTTP server inside the VM to execute Python snippets (primarily using `pyautogui`), retrieve screenshots, and fetch the accessibility tree [aios/tool/virtual_env/controllers/python.py:13-110]().
2.  **SetupController**: Handles environment preparation. It performs actions such as downloading files, uploading local assets, changing wallpapers, and configuring browser settings before a task begins [aios/tool/virtual_env/controllers/setup.py:31-135]().

**Sources:** [aios/tool/virtual_env/desktop_env.py:63-110](), [aios/tool/virtual_env/controllers/python.py:13-110](), [aios/tool/virtual_env/controllers/setup.py:31-135]()

## MCP Server Bridge

LiteCUA integrates with the AIOS Kernel via an MCP server (`aios/tool/mcp_server.py`). This bridge exposes desktop actions as high-level tools that agents can invoke.

| Tool Name | Description | Implementation |
| :--- | :--- | :--- |
| `move_mouse` | Moves mouse to X/Y coordinates | `pyautogui.moveTo(x, y)` |
| `click` | Clicks at current or specified position | `pyautogui.click(...)` |
| `typing` | Types text with optional overwrite/enter | `pyautogui.write(text)` |
| `switch_applications` | Switches focus using `wmctrl` | Linux window management commands |
| `drag_and_drop` | Drags from (x1, y1) to (x2, y2) | `pyautogui.dragTo(...)` |
| `scroll` | Scrolls vertically or horizontally | `pyautogui.vscroll` / `hscroll` |

**Sources:** [aios/tool/mcp_server.py:26-133]()

## Accessibility Tree Retrieval

LiteCUA provides a heuristic-based mechanism to process the OS accessibility tree, which is essential for agents to understand GUI structure without relying solely on vision.

### Processing Pipeline
1.  **Retrieval**: `PythonController.get_accessibility_tree()` fetches the XML representation from the guest OS [aios/tool/virtual_env/controllers/python.py:45-65]().
2.  **Parsing**: `find_leaf_nodes` traverses the XML to identify interactive elements [aios/tool/virtual_env/accessibility_tree_wrap/heuristic_retrieve.py:8-26]().
3.  **Filtering**: `judge_node` filters nodes based on visibility, enabled state, and platform-specific attributes (Ubuntu vs. Windows) [aios/tool/virtual_env/accessibility_tree_wrap/heuristic_retrieve.py:38-91]().
4.  **Annotation**: `draw_bounding_boxes` can overlay detected elements onto screenshots for debugging or visual reasoning [aios/tool/virtual_env/accessibility_tree_wrap/heuristic_retrieve.py:105-167]().

"Accessibility Tree Data Flow"
```mermaid
graph LR
    [Guest_OS] -- "XML_Data" --> [PythonController_get_accessibility_tree]
    [PythonController_get_accessibility_tree] -- "ET.fromstring" --> [find_leaf_nodes]
    [find_leaf_nodes] -- "Node_Iteration" --> [judge_node]
    [judge_node] -- "Filtering_Logic" --> [filter_nodes]
    [filter_nodes] -- "Annotated_Nodes" --> [draw_bounding_boxes]
```
**Sources:** [aios/tool/virtual_env/controllers/python.py:45-65](), [aios/tool/virtual_env/accessibility_tree_wrap/heuristic_retrieve.py:8-167]()

## Evaluator Framework

LiteCUA includes an evaluator framework to benchmark agent performance on desktop tasks.

### Evaluation Logic
The `DesktopEnv` utilizes evaluators and metrics defined in `virtual_env.evaluators` [aios/tool/virtual_env/desktop_env.py:13-14]().
- **Getters**: Extract specific data from the environment (e.g., file content, URL in browser) [aios/tool/virtual_env/desktop_env.py:19-19]().
- **Metrics**: Compare the actual state against the expected state to return a success score [aios/tool/virtual_env/desktop_env.py:18-18]().
- **Task Config**: The `_set_task_info` method loads task definitions, which include the initial setup requirements and the evaluation criteria [aios/tool/virtual_env/desktop_env.py:149-154]().

**Sources:** [aios/tool/virtual_env/desktop_env.py:13-154]()

---

