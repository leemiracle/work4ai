<!-- source: DeepWiki mcp.deepwiki.com · repo PaulDanielML/MuJoCo_RL_UR5 · page 7 Utilities · fetched 2026-12-07 -->

# Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decorators.py](decorators.py)
- [mean_and_std](mean_and_std)
- [normalize.py](normalize.py)

</details>



This page documents the utility functions and tools provided in the MuJoCo_RL_UR5 repository. These utilities support the core functionality of the system by providing common helper functions, debugging tools, and data processing capabilities that are used across different components of the codebase.

For information about image processing specifically, see [Image Processing](#7.1).

## Overview of Utilities

The MuJoCo_RL_UR5 repository includes several utility modules that provide functionality to support the development, debugging, and operation of the reinforcement learning agents and their environment.

```mermaid
graph TD
    subgraph "Utility Components"
        Decorators["Decorators
        (Function Wrappers)"]
        Normalize["Image Normalization
        Tools"]
    end
    
    subgraph "System Components"
        RLAgents["RL Agents"]
        GraspEnv["Grasp Environment"]
        OfflineTraining["Offline Training"]
    end
    
    Decorators -->|"Supports"| RLAgents
    Decorators -->|"Supports"| GraspEnv
    Normalize -->|"Provides stats for"| RLAgents
    Normalize -->|"Provides stats for"| OfflineTraining
```

Sources: [decorators.py](), [normalize.py]()

## Python Decorators

The `decorators.py` file provides several useful Python decorators that can be applied to functions throughout the codebase to add additional functionality without modifying the function code directly.

### Timer Decorator

The `timer` decorator measures and reports the execution time of the decorated function. This is useful for performance analysis and optimization.

```python
@timer
def my_function():
    # Function will be timed when called
    pass
```

### Debug Decorator

The `debug` decorator provides detailed logging of function calls, including arguments and return values. It's particularly helpful for debugging complex interactions within the system.

```python
@debug
def complex_function(arg1, arg2):
    # Function calls will be logged with arguments and return values
    return result
```

The debug decorator handles different return types intelligently:
- For dictionaries: Prints keys and values with type information
- For NumPy arrays: Prints shape and contents (for small arrays)
- For other types: Prints the return value directly

### Type Assertion Decorator

The `typeassert` decorator performs runtime type checking on function arguments. This helps catch type-related bugs early in the development process.

```python
@typeassert(int, str)
def function_requiring_specific_types(number_arg, string_arg):
    # Arguments will be checked for correct types
    pass
```

### Dictionary to List Converter

The `dict2list` decorator converts dictionary return values to NumPy arrays. This is particularly useful for processing observation data that needs to be converted to a consistent format.

Sources: [decorators.py:7-107]()

## Image Normalization Utilities

The repository includes utilities for normalizing image data, which is crucial for training stable and effective reinforcement learning agents with visual inputs.

### Normalization Process

```mermaid
flowchart TD
    A["Environment Reset"] -->|"Collect 100 images"| B["RGB and Depth Images"]
    B --> C["Split into Channels"]
    C --> D["Red Channel"]
    C --> E["Green Channel"]
    C --> F["Blue Channel"]
    C --> G["Depth Channel"]
    D --> H["Calculate Mean/Std"]
    E --> H
    F --> H
    G --> H
    H --> I["Save to 'mean_and_std' File"]
    I --> J["Load in RL Agents"]
    J --> K["Normalize Observations"]
```

The `normalize.py` script calculates the mean and standard deviation for each channel (red, green, blue, and depth) across a sample of 100 images from the grasping environment. These statistics are then used to normalize the input observations for the reinforcement learning agents.

Steps in the normalization process:
1. Collect 100 RGB-D images from the environment
2. Split images into their component channels
3. Calculate mean and standard deviation for each channel
4. Save these statistics to a file named "mean_and_std"
5. Load these statistics when initializing agents to normalize observations

Sources: [normalize.py:1-76]()

### Using Normalization Statistics

The normalization statistics are saved to a file and can be loaded by other components of the system. The saved file contains the following values in order:
- Mean of red channel
- Mean of green channel
- Mean of blue channel
- Mean of depth channel
- Standard deviation of red channel
- Standard deviation of green channel
- Standard deviation of blue channel
- Standard deviation of depth channel

To load and use these values:

```python
import pickle

with open('mean_and_std', 'rb') as file:
    values = pickle.loads(file.read())
    
# values[0:4] contains means for R,G,B,D channels
# values[4:8] contains standard deviations for R,G,B,D channels
```

These normalization statistics help ensure that the neural networks receive input data with a consistent scale, which improves training stability and performance.

Sources: [normalize.py:61-76](), [mean_and_std]()

## Integration with System Components

The utility modules integrate with various components of the MuJoCo_RL_UR5 system, providing support functions that enhance the functionality of the core modules.

```mermaid
graph TD
    subgraph "Utility Functions"
        timer["@timer
        Time Function Execution"]
        debug["@debug
        Detailed Function Logging"]
        typeassert["@typeassert
        Runtime Type Checking"]
        dict2list["@dict2list
        Convert Dict to Array"]
        normalize["normalize.py
        Calculate Image Statistics"]
    end
    
    subgraph "System Components"
        controller["MJ_Controller"]
        env["GraspEnv"]
        dqn["DQN Agent"]
        reinforce["REINFORCE Agent"]
        multi["Multidiscrete Agent"]
        offline["Offline Training"]
    end
    
    timer -->|"Performance Analysis"| controller
    timer -->|"Performance Analysis"| env
    debug -->|"Debugging Support"| controller
    debug -->|"Debugging Support"| env
    debug -->|"Debugging Support"| dqn
    debug -->|"Debugging Support"| reinforce
    debug -->|"Debugging Support"| multi
    typeassert -->|"Type Safety"| controller
    typeassert -->|"Type Safety"| env
    dict2list -->|"Observation Processing"| dqn
    dict2list -->|"Observation Processing"| reinforce
    dict2list -->|"Observation Processing"| multi
    normalize -->|"Observation Normalization"| dqn
    normalize -->|"Observation Normalization"| reinforce
    normalize -->|"Observation Normalization"| multi
    normalize -->|"Observation Normalization"| offline
```

Sources: [decorators.py](), [normalize.py]()

## Summary

The utility modules in the MuJoCo_RL_UR5 repository provide important supporting functionality:

1. **Decorator Functions**: Enhance functions with additional capabilities like timing, debugging, type checking, and data conversion
2. **Image Normalization**: Calculate and provide statistics for normalizing image observations

These utilities help improve code quality, debuggability, and training performance throughout the system. By providing common functionality that can be reused across different components, they contribute to a more maintainable and robust codebase.

---

