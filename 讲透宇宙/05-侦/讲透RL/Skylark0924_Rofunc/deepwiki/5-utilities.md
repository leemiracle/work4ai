<!-- source: DeepWiki mcp.deepwiki.com · repo Skylark0924/Rofunc · page 5 Utilities · fetched 2026-11-13 -->

# Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/python-package.yml](.github/workflows/python-package.yml)
- [.gitignore](.gitignore)
- [MANIFEST.in](MANIFEST.in)
- [examples/robolab/example_ergo_manip.py](examples/robolab/example_ergo_manip.py)
- [requirements.txt](requirements.txt)
- [rofunc/__init__.py](rofunc/__init__.py)
- [rofunc/config/utils.py](rofunc/config/utils.py)
- [rofunc/utils/oslab/path.py](rofunc/utils/oslab/path.py)
- [rofunc/utils/robolab/kinematics/kinpy_utils.py](rofunc/utils/robolab/kinematics/kinpy_utils.py)
- [rofunc/utils/robolab/kinematics/pytorch_kinematics_utils.py](rofunc/utils/robolab/kinematics/pytorch_kinematics_utils.py)
- [rofunc/utils/visualab/trajectory.py](rofunc/utils/visualab/trajectory.py)
- [rofunc/utils/visualab/utils.py](rofunc/utils/visualab/utils.py)
- [setup.py](setup.py)
- [tests/test_tpgmm.py](tests/test_tpgmm.py)
- [tests/test_tpgmm_bi.py](tests/test_tpgmm_bi.py)
- [tests/test_tpgmr.py](tests/test_tpgmr.py)

</details>



## Purpose and Scope

The Utilities system in Rofunc provides a comprehensive set of supporting modules and functions that enable robot learning, data processing, visualization, and manipulation. This system serves as the foundation for many core functionalities in the Rofunc framework, offering reusable components across different parts of the framework.

The main modules in the Utilities system include:

1. `visualab` - Visualization tools for trajectories, frames, and data
2. `robolab` - Robotics utilities for kinematics, coordinate transformations, and ergonomics
3. `datalab` - Data processing utilities for generation and manipulation of data
4. `logger` - Logging utilities for tracking and debugging
5. `oslab` - Operating system utilities for path management and package handling
6. `maniplab` - Manipulation utilities for robot manipulation tasks

For information about specific learning methods implemented using these utilities, see [Learning Framework](#2).

## System Architecture

The following diagram illustrates the main components of the Utilities system and their relationships:

```mermaid
graph TD
    subgraph "Utils"["Utilities System"]
        Visualab["visualab"]
        Robolab["robolab"]
        Datalab["datalab"]
        Logger["logger"]
        OSlab["oslab"]
        Maniplab["maniplab"]
    end

    Visualab --> |"provides"| VisFunctions["Trajectory plotting\nFrame visualization"]
    Robolab --> |"provides"| KinematicsUtils["IK solvers\nCoordinate transforms\nErgonomics"]
    Datalab --> |"provides"| DataUtils["Data generators\nPrimitives"]
    OSlab --> |"provides"| PathUtils["Path management\nPackage utilities"]
    Logger --> |"provides"| LogUtils["Formatted logging"]
    Maniplab --> |"provides"| ManipUtils["FK calculation\nManipulability analysis"]

    Visualab -.-> |"uses"| Robolab
    Robolab -.-> |"uses"| OSlab
    Datalab -.-> |"uses"| Visualab
    Maniplab -.-> |"uses"| Visualab
    Maniplab -.-> |"uses"| Robolab
```

Sources: [rofunc/__init__.py:18-26](), [rofunc/utils/visualab/trajectory.py:15-193](), [rofunc/utils/visualab/utils.py:15-276](), [rofunc/utils/oslab/path.py:15-89]()

## Integration with Rofunc Framework

The Utilities system integrates with other components of the Rofunc framework:

```mermaid
graph TD
    subgraph "RofuncFramework"["Rofunc Framework"]
        Learning["Learning Algorithms"]
        Simulation["Simulation"]
        DataCollection["Data Collection"]
        PlanningControl["Planning & Control"]
        Utils["Utilities"]
    end
    
    Learning --> |"uses"| Utils
    Simulation --> |"uses"| Utils
    DataCollection --> |"uses"| Utils
    PlanningControl --> |"uses"| Utils
    
    subgraph "Utils"["Utilities"]
        Visualab["visualab"]
        Robolab["robolab"]
        Datalab["datalab"]
        Logger["logger"]
        OSlab["oslab"]
        Maniplab["maniplab"]
    end
    
    Learning --> |"visualizes results"| Visualab
    Learning --> |"processes data"| Datalab
    Learning --> |"logs progress"| Logger
    
    Simulation --> |"uses kinematics"| Robolab
    Simulation --> |"visualizes state"| Visualab
    
    DataCollection --> |"processes data"| Datalab
    DataCollection --> |"visualizes data"| Visualab
    
    PlanningControl --> |"uses kinematics"| Robolab
    PlanningControl --> |"visualizes trajectories"| Visualab
```

Sources: [rofunc/__init__.py:18-28](), [setup.py:14-60]()

## Visualization Tools (visualab)

The `visualab` module provides tools for visualizing trajectories, coordinate frames, and other data. It is used throughout the Rofunc framework for debugging, analysis, and presentation of results.

### Trajectory Visualization

The primary trajectory visualization components include:

| Function | Description |
|----------|-------------|
| `traj_plot()` | High-level function that automatically selects between 2D and 3D plotting based on input data |
| `traj_plot2d()` | Plots 2D trajectories with start/end points and optional legends |
| `traj_plot3d()` | Plots 3D trajectories with optional orientation visualization |

Example usage:
```python
import rofunc as rf
import numpy as np

# 2D trajectory
data_2d = [np.array([[0, 0], [1, 1], [2, 3]]), 
           np.array([[0, 0], [1, 2], [4, 2]])]
fig = rf.visualab.traj_plot(data_2d, legend='2D Trajectory')

# 3D trajectory with orientation
data_3d = [np.array([[0, 0, 0, 1, 0, 0, 0], [1, 1, 1, 0, 1, 0, 0]])]
fig = rf.visualab.traj_plot(data_3d, legend='3D Trajectory', ori=True)
```

Sources: [rofunc/utils/visualab/trajectory.py:30-193]()

### Frame Visualization

The module also provides utilities for visualizing coordinate frames:

| Function/Class | Description |
|----------------|-------------|
| `set_axis()` | Configures a matplotlib 3D axis with appropriate ranges and labels |
| `plot_basis()` | Plots coordinate frame (basis vectors) at a specified position with a given rotation |
| `Frame` | Class representing a coordinate frame for visualization |
| `make_3d_axis()` | Creates a new 3D axis with configurable parameters |

Sources: [rofunc/utils/visualab/utils.py:28-276]()

## Robotics Utilities (robolab)

The `robolab` module provides utilities for robotics applications, including kinematics, coordinate transformations, and ergonomics.

### Kinematics

```mermaid
graph TD
    subgraph "Kinematics"["Kinematics Framework"]
        BuildChain["build_chain_from_model()"]
        IK["InverseKinematics"]
        PseudoInvIK["PseudoInverseIK"]
        PseudoInvSVDIK["PseudoInverseIKWithSVD"]
        LineSearch["LineSearch"]
        BacktrackLS["BacktrackingLineSearch"]
        IKSolution["IKSolution"]
    end
    
    BuildChain --> |"creates"| Chain["Robot Kinematic Chain"]
    IK --> |"parent class of"| PseudoInvIK
    PseudoInvIK --> |"parent class of"| PseudoInvSVDIK
    LineSearch --> |"parent class of"| BacktrackLS
    IK --> |"uses"| LineSearch
    IK --> |"returns"| IKSolution
    Chain --> |"used by"| IK
```

The kinematics utilities include:

- `build_chain_from_model()`: Creates a kinematic chain from URDF or MuJoCo XML files
- `InverseKinematics`: Base class for inverse kinematics solvers
- `PseudoInverseIK`: Implementation using the pseudo-inverse method
- `PseudoInverseIKWithSVD`: Enhanced implementation using SVD for better numerical stability

Sources: [rofunc/utils/robolab/kinematics/pytorch_kinematics_utils.py:1-476](), [rofunc/utils/robolab/kinematics/kinpy_utils.py:1-29]()

### Coordinate Transformations

The coordinate transformation utilities provide tools for working with different coordinate representations including:

- Homogeneous transformation matrix conversions
- Rotation matrix validation
- Quaternion operations

Sources: [rofunc/utils/visualab/trajectory.py:124-133]()

### Ergonomics

The ergonomics utilities provide tools for assessing human or robot postures:

```mermaid
graph TD
    subgraph "Ergonomics"["Ergonomics Framework"]
        UADegree["UpperArmDegree"]
        LADegree["LADegrees"]
        TrunkDegree["TrunkDegree"]
        UAREBA["UAREBA"]
        LAREBA["LAREBA"]
        TrunkREBA["TrunkREBA"]
    end
    
    UADegree --> |"calculates"| UAAngles["Upper Arm Angles"]
    LADegree --> |"calculates"| LAAngles["Lower Arm Angles"]
    TrunkDegree --> |"calculates"| TrunkAngles["Trunk Angles"]
    
    UAAngles --> |"assessed by"| UAREBA
    LAAngles --> |"assessed by"| LAREBA
    TrunkAngles --> |"assessed by"| TrunkREBA
    
    UAREBA --> |"produces"| REBAScores["REBA Scores"]
    LAREBA --> |"produces"| REBAScores
    TrunkREBA --> |"produces"| REBAScores
```

As shown in the example code, these tools can evaluate ergonomic metrics from skeleton positions.

Sources: [examples/robolab/example_ergo_manip.py:34-69]()

## Data Processing Utilities (datalab)

The `datalab` module provides utilities for generating and processing data for machine learning:

```mermaid
graph LR
    subgraph "Datalab"["Data Processing"]
        DataGen["data_generator"]
        Primitive["primitive"]
    end
    
    subgraph "DataGen"["Data Generation"]
        BezierDemo["multi_bezier_demos()"]
        DrawArc["draw_arc()"]
    end
    
    subgraph "ML"["Machine Learning"]
        TPGMM["TPGMM"]
        TPGMR["TPGMR"]
        TPGMMBi["TPGMMBi"]
        TPGMM_RPCtrl["TPGMM_RPCtrl"]
    end
    
    DataGen --> |"feeds"| ML
    Primitive --> |"used by"| ML
```

Key components include:

- Data generation functions (`multi_bezier_demos()`, `draw_arc()`) for creating synthetic demonstration data
- Machine learning classes for Task-Parameterized Gaussian Mixture Models (TPGMM) and related methods

Sources: [tests/test_tpgmm.py:1-102](), [tests/test_tpgmr.py:1-39](), [tests/test_tpgmm_bi.py:1-65]()

## OS Utilities (oslab)

The `oslab` module provides utilities for operating system related tasks:

| Function | Description |
|----------|-------------|
| `get_rofunc_path()` | Returns the path to the Rofunc package or a specific subdirectory |
| `check_package_exist()` | Checks if a Python package is installed and installs it if not |
| `is_absl_path()` | Determines if a path is absolute |
| `check_ckpt_exist()` | Checks if a checkpoint file exists in the pre-trained models directory |

Sources: [rofunc/utils/oslab/path.py:16-89]()

## Configuration Utilities (config)

The configuration utilities provide tools for loading and managing configuration files using Hydra:

| Function | Description |
|----------|-------------|
| `get_config()` | Loads configuration files for various Rofunc components |
| `get_sim_config()` | Loads simulator-specific configuration files |
| `print_config()` | Displays configuration in a readable format |
| `omegaconf_to_dict()` | Converts OmegaConf configurations to Python dictionaries |
| `dict_to_omegaconf()` | Converts Python dictionaries to OmegaConf configurations |

Sources: [rofunc/config/utils.py:16-708]()

## Example Use Cases

### Trajectory Visualization and Analysis

```python
import rofunc as rf
import numpy as np
import matplotlib.pyplot as plt

# Create 3D trajectory data
trajectory = np.array([
    [0, 0, 0, 1, 0, 0, 0],  # x,y,z,qw,qx,qy,qz
    [1, 1, 1, 0.9, 0.1, 0, 0],
    [2, 2, 2, 0.8, 0.2, 0, 0]
])

# Plot trajectory with orientation frames
fig = rf.visualab.traj_plot3d([trajectory], legend="Robot Path", ori=True)
plt.show()

# Save the figure
rf.visualab.save_img(fig, save_dir="./figures", fig_name="robot_trajectory")
```

### Inverse Kinematics Solving

```python
import rofunc as rf
import torch
import numpy as np

# Load robot model
chain = rf.robolab.kinematics.build_chain_from_model("robot.urdf")

# Create IK solver with regularization and line search
line_search = rf.robolab.kinematics.BacktrackingLineSearch(max_lr=0.5)
ik_solver = rf.robolab.kinematics.PseudoInverseIK(
    chain, 
    pos_tolerance=1e-3,
    rot_tolerance=1e-2,
    num_retries=5,
    line_search=line_search,
    regularlization=1e-6
)

# Define target pose as a homogeneous transformation matrix
target_pose = torch.tensor([
    [1, 0, 0, 0.5],
    [0, 1, 0, 0.3],
    [0, 0, 1, 0.7],
    [0, 0, 0, 1]
], dtype=torch.float32).unsqueeze(0)  # Add batch dimension

# Solve IK
solution = ik_solver.solve(target_pose)

# Check if solution converged
if solution.converged_any.any():
    best_solution_idx = solution.err_pos.argmin(dim=1)
    joint_angles = solution.solutions[0, best_solution_idx]
    print(f"Solution found: {joint_angles}")
else:
    print("No solution found")
```

### Task-Parameterized Learning from Demonstration

```python
import rofunc as rf
import numpy as np

# Generate demonstration data
demo_points = np.array([
    [[0, 0], [1, 2], [3, 1], [4, 3]],
    [[0, 1], [1, 3], [3, 2], [4, 3]],
    [[0, -1], [1, 1], [3, 0], [4, 3]]
])
demos = rf.datalab.data_generator.multi_bezier_demos(demo_points)

# Define task parameters
start_frames = [demo[0] for demo in demos]
end_frames = [demo[-1] for demo in demos]
task_params = {
    'frame_origins': [start_frames, end_frames], 
    'frame_names': ['start', 'end']
}

# Create and fit TP-GMM model
model = rf.RofuncML.TPGMM(demos, task_params)
tpgmm_model = model.fit()

# Reproduce trajectory for a new situation
reproduced_traj, _ = model.reproduce(tpgmm_model, show_demo_idx=2)

# Visualize results
rf.visualab.traj_plot(demos + [reproduced_traj], 
                    legend="TP-GMM Reproduction")
```

## Conclusion

The Utilities system in Rofunc provides a comprehensive set of tools that support various aspects of robot learning and manipulation. These modular components enable researchers and developers to efficiently implement and test complex robotics algorithms while providing robust visualization, data processing, and mathematical tools.

For more information about specific utility subsystems, see:
- [Visualization Tools](#5.1)
- [Kinematics and Dynamics](#5.2) 
- [Coordinate Transformations](#5.3)

---

