<!-- source: DeepWiki mcp.deepwiki.com · repo peteanderson80/Matterport3DSimulator · page 3 Python Integration · fetched 2026-11-13 -->

# Python Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/driver/driver.py](src/driver/driver.py)
- [src/lib_python/MatterSimPython.cpp](src/lib_python/MatterSimPython.cpp)

</details>



This document describes the Python integration for the Matterport3D Simulator, which enables Python applications to interact with the simulator's C++ core. It explains how the C++ simulator is exposed to Python, the available Python interfaces, and how to use them in applications. For detailed information about the underlying C++ simulator, see [Core Architecture](#2) and [Simulator Class](#2.1).

## Architecture Overview

The Python integration allows Python code to interact with the Matterport3D Simulator's C++ core through bindings created with the pybind11 library. This approach provides Python developers with the performance benefits of the C++ implementation while allowing for the ease of use and rapid development that Python offers.

```mermaid
graph TD
    subgraph "C++ Core"
        CPPSim["Simulator (C++)"] --> CPPState["SimState (C++)"]
        CPPSim --> CPPView["Viewpoint (C++)"]
        CPPSim --> NavGraph["NavGraph (C++)"]
        CPPSim --> Render["Rendering Pipeline (C++)"]
    end

    subgraph "Python Bindings"
        Pybind11["pybind11"] --> SimBind["Simulator Binding"]
        Pybind11 --> StateBind["SimState Binding"]
        Pybind11 --> ViewBind["Viewpoint Binding"]
        Pybind11 --> CBFBind["Cross Bilateral Filter"]
    end

    subgraph "Python Interface"
        PySim["MatterSim.Simulator"] --> PyState["MatterSim.SimState"]
        PySim --> PyView["MatterSim.ViewPoint"]
        PySim --> PyCBF["MatterSim.cbf()"]
    end

    CPPSim --> Pybind11
    CPPState --> Pybind11
    CPPView --> Pybind11

    SimBind --> PySim
    StateBind --> PyState
    ViewBind --> PyView
    CBFBind --> PyCBF

    subgraph "Python Applications"
        Driver["driver.py"] --> PySim
        R2R["R2R Navigation"] --> PySim
    end
```

Sources: [src/lib_python/MatterSimPython.cpp](), [src/driver/driver.py]()

## Python Bindings Implementation

The Python bindings are implemented in [src/lib_python/MatterSimPython.cpp]() using pybind11, which creates a Python module named `MatterSim` that exposes the C++ simulator classes and functions to Python.

```mermaid
graph LR
    subgraph "MatterSimPython.cpp"
        ModuleDef["PYBIND11_MODULE(MatterSim, m)"]
        ViewpointClass["py::class_<Viewpoint>"]
        SimStateClass["py::class_<SimState>"]
        SimulatorClass["py::class_<Simulator>"]
        CBFFunction["m.def(\"cbf\", &mattersim::cbf)"]
    end

    ModuleDef --> ViewpointClass
    ModuleDef --> SimStateClass
    ModuleDef --> SimulatorClass
    ModuleDef --> CBFFunction

    subgraph "Python Import"
        Import["import MatterSim"]
        SimInit["sim = MatterSim.Simulator()"]
    end

    ViewpointClass --> Import
    SimStateClass --> Import
    SimulatorClass --> Import
    CBFFunction --> Import
    Import --> SimInit
```

Sources: [src/lib_python/MatterSimPython.cpp:29-93]()

The Python module exposes the following core components:

1. **Simulator Class**: The main interface for controlling the simulator
2. **SimState Class**: Represents the current state of the simulator
3. **ViewPoint Class**: Represents viewpoints in the navigation graph
4. **Cross Bilateral Filter (cbf) Function**: Utility for depth processing

## Exposed Classes and Methods

### Simulator Class

The `Simulator` class is the primary interface for controlling the simulator. It provides methods for initialization, episode management, and navigation.

| Method | Description |
|--------|-------------|
| `setDatasetPath(path)` | Sets the path to the Matterport3D dataset |
| `setNavGraphPath(path)` | Sets the path to the navigation graph data |
| `setRenderingEnabled(enabled)` | Enables or disables rendering |
| `setCameraResolution(width, height)` | Sets the camera resolution |
| `setCameraVFOV(vfov)` | Sets the vertical field of view |
| `setDepthEnabled(enabled)` | Enables or disables depth image generation |
| `setBatchSize(size)` | Sets the batch size for parallel processing |
| `setSeed(seed)` | Sets the random seed |
| `initialize()` | Initializes the simulator |
| `newEpisode(scanIds, viewpointIds, headings, elevations)` | Starts a new episode with specified parameters |
| `newRandomEpisode(scanIds)` | Starts a new episode with random viewpoints |
| `getState()` | Returns the current state |
| `makeAction(index, heading, elevation)` | Makes an action in the environment |
| `close()` | Closes the simulator |

Sources: [src/lib_python/MatterSimPython.cpp:70-92]()

### SimState Class

The `SimState` class represents the current state of the simulator. It includes properties for the current view, location, and navigation options.

| Property | Description |
|----------|-------------|
| `scanId` | ID of the current scan |
| `step` | Current step number in the episode |
| `rgb` | RGB image of the current view |
| `depth` | Depth image of the current view (if enabled) |
| `location` | Current location (Viewpoint) |
| `heading` | Current heading angle |
| `elevation` | Current elevation angle |
| `viewIndex` | Current view index |
| `navigableLocations` | List of locations that can be navigated to |

Sources: [src/lib_python/MatterSimPython.cpp:60-69]()

### ViewPoint Class

The `ViewPoint` class represents a location in the environment that can be navigated to.

| Property | Description |
|----------|-------------|
| `viewpointId` | Unique identifier of the viewpoint |
| `ix` | Index of the viewpoint |
| `x`, `y`, `z` | 3D coordinates of the viewpoint |
| `rel_heading` | Relative heading to the viewpoint |
| `rel_elevation` | Relative elevation to the viewpoint |
| `rel_distance` | Distance to the viewpoint |

Sources: [src/lib_python/MatterSimPython.cpp:31-39]()

### Cross Bilateral Filter

The module also exposes a `cbf` (Cross Bilateral Filter) function for depth image processing, which can be used to improve the quality of depth images.

Sources: [src/lib_python/MatterSimPython.cpp:10-23](), [src/lib_python/MatterSimPython.cpp:30]()

## Usage Example

Below is a simplified example of how to use the Python interface, based on the [src/driver/driver.py]() script:

```python
import MatterSim
import numpy as np

# Initialize the simulator
sim = MatterSim.Simulator()
sim.setCameraResolution(800, 600)
sim.setCameraVFOV(math.radians(60))
sim.setDepthEnabled(True)
sim.initialize()

# Start a new episode
sim.newRandomEpisode(['1LXtFkjw3qL'])  # Start with a specific scan ID

# Main interaction loop
while True:
    # Make an action (navigate or rotate)
    sim.makeAction([location_idx], [heading_change], [elevation_change])
    
    # Get the current state
    state = sim.getState()[0]
    
    # Access RGB and depth images
    rgb = np.array(state.rgb, copy=False)
    depth = np.array(state.depth, copy=False)
    
    # Access navigable locations
    locations = state.navigableLocations
    
    # Process and display images, handle user input, etc.
```

Key steps in using the simulator:

1. **Import the module**: `import MatterSim`
2. **Create a simulator instance**: `sim = MatterSim.Simulator()`
3. **Configure the simulator**: Set camera parameters, enable/disable features
4. **Initialize**: `sim.initialize()`
5. **Start an episode**: Use `newEpisode()` or `newRandomEpisode()`
6. **Interaction loop**: Make actions and get state updates

Sources: [src/driver/driver.py:1-74]()

## Integration with Task Environments

The Python interface serves as the foundation for higher-level task environments like the Room-to-Room (R2R) navigation task. These task environments build upon the basic simulator interface, adding task-specific functionality.

```mermaid
graph TD
    subgraph "Python Interface Layer"
        PySim["MatterSim.Simulator"]
        PyState["MatterSim.SimState"]
    end

    subgraph "Task Environment Layer"
        EnvBatch["EnvBatch"] --> PySim
        EnvBatch --> StateProcessing["State Processing"]
        R2RBatch["R2RBatch"] --> EnvBatch
        R2RBatch --> InstructionHandling["Instruction Handling"]
    end

    subgraph "Agent Layer"
        BaseAgent["BaseAgent"] --> R2RBatch
        Seq2SeqAgent["Seq2SeqAgent"] --> BaseAgent
        RandomAgent["RandomAgent"] --> BaseAgent
    end

    PySim --> PyState
    StateProcessing --> PyState
```

For detailed information about the R2R task implementation, see [Room-to-Room (R2R) Navigation](#4).

Sources: [src/driver/driver.py](), [src/lib_python/MatterSimPython.cpp]()

## Performance Considerations

The Python integration is designed to be efficient while providing ease of use. Key performance features include:

1. **Direct memory access**: The binding uses buffer protocol to avoid copying large data (like images) between C++ and Python
2. **Batch processing**: Multiple simulator instances can be run in parallel using the batch processing functionality
3. **Preloading**: Environment data can be preloaded to improve performance during runtime

When performance is critical, consider:
- Setting appropriate batch sizes
- Enabling preloading for frequently accessed environments
- Being mindful of image resolution settings

Sources: [src/lib_python/MatterSimPython.cpp:40-59]()

---

