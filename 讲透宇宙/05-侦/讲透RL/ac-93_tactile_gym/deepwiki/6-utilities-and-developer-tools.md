<!-- source: DeepWiki mcp.deepwiki.com · repo ac-93/tactile_gym · page 6 Utilities and Developer Tools · fetched 2026-12-07 -->

# Utilities and Developer Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tactile_gym/utils/pybullet_draw_utils.py](tactile_gym/utils/pybullet_draw_utils.py)

</details>



The `tactile_gym` codebase includes a suite of utility modules designed to simplify interaction with the PyBullet physics engine and manage the filesystem during training and evaluation. These tools provide essential support for visual debugging of robot kinematics and the serialization of experiment configurations.

The utility system is primarily divided into two functional areas:
1.  **PyBullet Visualization Tools**: Functions that leverage the PyBullet GUI to draw debug lines, coordinate frames, and vectors, allowing developers to verify transformations in 3D space.
2.  **General File and Data Helpers**: Standardized methods for directory management and JSON serialization, ensuring consistent logging and model storage across different RL tasks.

### System Architecture Overview

The following diagram illustrates how these utility modules interface with the core environment and robot layers to facilitate development and debugging.

**Utility Integration Map**
```mermaid
graph TD
    subgraph "Core Systems"
        [BaseRobotArm]
        [BaseTactileEnv]
        [train_agent.py]
    end

    subgraph "Utilities Module"
        [pybullet_draw_utils.py]
        [general_utils.py]
    end

    [BaseRobotArm] -->|draw_EE / draw_TCP| [pybullet_draw_utils.py]
    [BaseTactileEnv] -->|visualize_contact| [pybullet_draw_utils.py]
    [train_agent.py] -->|check_dir / save_json_obj| [general_utils.py]
    
    style [pybullet_draw_utils.py] stroke-dasharray: 5 5
    style [general_utils.py] stroke-dasharray: 5 5
```
**Sources:** [tactile_gym/utils/pybullet_draw_utils.py:1-25](), [tactile_gym/utils/general_utils.py:1-110]()

---

### PyBullet Draw Utilities

The `pybullet_draw_utils.py` module provides a wrapper around the `p.addUserDebugLine` API [tactile_gym/utils/pybullet_draw_utils.py:15-15](). These tools are critical for verifying the alignment of the End Effector (EE), Tool Center Point (TCP), and the Workframe during task execution.

Key functionalities include:
*   **Vector Visualization**: `plot_vector` renders directional data (such as contact normals or force vectors) as colored lines in the simulation GUI [tactile_gym/utils/pybullet_draw_utils.py:5-16]().
*   **Coordinate Frame Rendering**: Functions like `draw_EE` and `draw_TCP` (documented in detail in the child page) allow developers to see the orientation of robot links in real-time.
*   **Line Drawing**: `plot_line` facilitates the drawing of trajectories or bounding boxes for spatial reference [tactile_gym/utils/pybullet_draw_utils.py:18-25]().

For a detailed API reference and usage examples within the `BaseRobotArm` class, see **[PyBullet Draw Utilities](#6.1)**.

**Sources:** [tactile_gym/utils/pybullet_draw_utils.py:5-25]()

---

### General Utilities

The `general_utils.py` module contains boilerplate logic for filesystem operations and data handling. It is used extensively by the training pipeline to manage the `saved_models/` directory and ensure that experiment hyperparameters are reproducible.

Key components include:
*   **Directory Management**: `check_dir()` ensures that target paths for saving models or logs exist before writing, preventing runtime crashes during long training sessions [tactile_gym/utils/general_utils.py:11-19]().
*   **JSON Serialization**: `save_json_obj()` and `load_json_obj()` provide a standard interface for storing Python dictionaries (like `env_params` or `algo_params`) as human-readable files [tactile_gym/utils/general_utils.py:22-38]().
*   **Type Conversion**: `str2bool()` is a helper for parsing command-line arguments, converting string inputs from the terminal into Python boolean types [tactile_gym/utils/general_utils.py:101-110]().

For more information on how these utilities support the training workflow and parameter management, see **[General Utilities](#6.2)**.

**Sources:** [tactile_gym/utils/general_utils.py:11-110]()

---

### Code Entity Relationship

The following diagram bridges the natural language concepts of "Debugging" and "Data Management" to the specific code entities found in the `utils` directory.

**Utility Entity Mapping**
```mermaid
graph LR
    subgraph "Natural Language Concepts"
        A["Visual Debugging"]
        B["Parameter Logging"]
        C["CLI Argument Parsing"]
    end

    subgraph "Code Entity Space"
        A --- D["plot_vector()"]
        A --- E["plot_line()"]
        B --- F["save_json_obj()"]
        B --- G["check_dir()"]
        C --- H["str2bool()"]
    end

    D["plot_vector()"] -.-> |"defined in"| I["pybullet_draw_utils.py"]
    E["plot_line()"] -.-> |"defined in"| I["pybullet_draw_utils.py"]
    F["save_json_obj()"] -.-> |"defined in"| J["general_utils.py"]
    G["check_dir()"] -.-> |"defined in"| J["general_utils.py"]
    H["str2bool()"] -.-> |"defined in"| J["general_utils.py"]
```
**Sources:** [tactile_gym/utils/pybullet_draw_utils.py:5-25](), [tactile_gym/utils/general_utils.py:11-110]()

---

