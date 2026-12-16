<!-- source: DeepWiki mcp.deepwiki.com · repo EvolutionGym/evogym · page 6 Development Guide · fetched 2026-12-07 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MANIFEST.in](MANIFEST.in)
- [README.md](README.md)
- [images/teaser-low-res.gif](images/teaser-low-res.gif)
- [pyproject.toml](pyproject.toml)
- [setup.py](setup.py)

</details>



This guide provides information for developers who want to contribute to, extend, or modify Evolution Gym. It covers development environment setup, building from source, testing frameworks, and ways to extend the system's functionality. For information about using Evolution Gym as an end-user, refer to [Quick Start](#1.2) and [Tutorials and Examples](#5).

## Development Environment Setup

### Requirements

Before developing for Evolution Gym, you need the following installed:

- Python 3.7 to 3.10
- CMake (for building C++ extensions)
- C++ compiler:
  - Linux/macOS: GCC or Clang
  - Windows: Visual Studio 2017 build tools

Platform-specific dependencies:
- Linux: `xorg-dev libglu1-mesa-dev`
- macOS: No additional requirements
- Windows: Visual Studio 2017

Sources: [pyproject.toml:40-43](), [README.md:39-44]()

### Getting the Source Code

Clone the repository with submodules (important because the simulator uses external libraries):

```bash
git clone --recurse-submodules https://github.com/EvolutionGym/evogym.git
```

### Installing Dependencies

Install the required Python packages:

```bash
pip install -r requirements.txt
pip install -r requirements-dev.txt
```

### Installing in Development Mode

Install Evolution Gym in development mode:

```bash
pip install -e .
```

This command builds the C++ simulator and installs the package in development mode.

Sources: [README.md:45-61](), [README.md:169-173]()

## Build System Architecture

### Overview

Evolution Gym integrates C++ and Python code using CMake and pybind11. The system compiles the C++ simulator code into a Python extension named `evogym.simulator_cpp`.

#### Build System Flow

```mermaid
graph TD
    subgraph "Python Package"
        PythonCode["Python Code"]
        Init["__init__.py"]
        Envs["envs/"]
    end
    
    subgraph "C++ Source"
        CPP["C++ Source Files"]
        CMakeLists["CMakeLists.txt"]
        Pybind["pybind11 Bindings"]
    end
    
    subgraph "Build Process"
        Setup["setup.py"]
        CMakeExt["CMakeExtension Class"]
        CMakeBuild["CMakeBuild Class"]
        Compile["Compilation"]
    end
    
    subgraph "Result"
        Extension["simulator_cpp Extension"]
        PyAPI["Python API Classes"]
        EvoWorld["EvoWorld"]
        EvoSim["EvoSim"]
        EvoViewer["EvoViewer"]
    end
    
    PythonCode --> Init
    Init --> Envs
    CPP --> Pybind
    Pybind --> CMakeLists
    Setup --> CMakeExt
    CMakeExt --> CMakeBuild
    CMakeBuild --> Compile
    Compile --> Extension
    Extension --> PyAPI
    PyAPI --> EvoWorld
    PyAPI --> EvoSim
    PyAPI --> EvoViewer
    EvoWorld --> Envs
    EvoSim --> Envs
    EvoViewer --> Envs
```

Sources: [setup.py:12-65](), [pyproject.toml:1-15](), [MANIFEST.in:1-2]()

### Project Structure

Evolution Gym maintains a clear separation between Python and C++ code:

```
evogym/
├── evogym/              # Main package
│   ├── __init__.py      # Package initialization
│   ├── envs/            # Environment implementations
│   │   ├── __init__.py  # Environment registration
│   │   ├── sim_files/   # JSON files for environments
│   ├── simulator/       # C++ simulator code
│   │   ├── CMakeLists.txt  # CMake build configuration
├── examples/            # Example scripts
├── tutorials/           # Tutorial scripts
├── tests/               # Test files
├── setup.py             # Build script
├── pyproject.toml       # Project metadata
└── requirements.txt     # Package dependencies
```

Sources: [pyproject.toml:6-13]()

### CMake Build Process

The C++ simulator is built using a custom CMake process defined in `setup.py`:

1. The `CMakeExtension` class represents the C++ extension to be built
2. The `CMakeBuild` class handles the build process:
   - Checks for CMake installation
   - Configures CMake with appropriate arguments
   - Builds the extension and places it in the correct location

Sources: [setup.py:12-59]()

### Python-C++ Interface

#### Component Interaction

```mermaid
graph TD
    subgraph "C++ Simulator Backend"
        SimCore["Simulator Core"]
        PhysicsEngine["Physics Engine"]
        RenderingEngine["Rendering Engine"]
    end
    
    subgraph "Python Bindings"
        CPPModule["simulator_cpp Module"]
    end
    
    subgraph "Python API"
        EvoWorld["EvoWorld"]
        EvoSim["EvoSim"]
        EvoViewer["EvoViewer"]
        Environments["Gym Environments"]
    end
    
    SimCore --> CPPModule
    PhysicsEngine --> CPPModule
    RenderingEngine --> CPPModule
    
    CPPModule --> EvoWorld
    CPPModule --> EvoSim
    CPPModule --> EvoViewer
    
    EvoWorld --> Environments
    EvoSim --> Environments
    EvoViewer --> Environments
```

The interface between Python and C++ is implemented using three main classes:
- `EvoWorld`: Creates and manages the simulation world
- `EvoSim`: Handles physics simulation steps
- `EvoViewer`: Provides rendering capabilities

Sources: [README.md:138-159]()

## Testing Framework

### Test Organization

Evolution Gym uses pytest for testing. The test suite verifies both Python code and C++ simulator functionality.

#### Testing Architecture

```mermaid
graph TD
    subgraph "Test Suite"
        PyTest["pytest"]
        UnitTests["Unit Tests"]
        IntegrationTests["Integration Tests"]
        EnvTests["Environment Tests"]
    end
    
    subgraph "Test Execution"
        TestRunner["Test Runner"]
        ParallelExec["Parallel Execution (-n)"]
        Markers["Test Markers (lite)"]
    end
    
    subgraph "CI/CD Integration"
        GitHub["GitHub Actions"]
        Workflow["Workflow YAML"]
        BuildTests["Build Tests"]
        RunTests["Run Tests"]
    end
    
    PyTest --> UnitTests
    PyTest --> IntegrationTests
    PyTest --> EnvTests
    
    UnitTests --> TestRunner
    IntegrationTests --> TestRunner
    EnvTests --> TestRunner
    
    TestRunner --> ParallelExec
    TestRunner --> Markers
    
    GitHub --> Workflow
    Workflow --> BuildTests
    Workflow --> RunTests
    RunTests --> PyTest
```

Sources: [README.md:175-189](), [README.md:2-4]()

### Running Tests

To run the full test suite:

```bash
cd tests
pytest -s -v -n auto
```

For a faster test run with a subset of tests:

```bash
cd tests
pytest -s -v -n auto -m lite
```

Sources: [README.md:175-189]()

### Headless Testing

For testing in environments without display capabilities (like CI pipelines):

1. Create environments with `render_mode=None`:
   ```python
   env = gym.make('Walker-v0', body=body, render_mode=None)
   ```

2. When using the low-level API, avoid calling the render method:
   ```python
   world = EvoWorld.from_json(os.path.join('world_data', 'simple_environment.json'))
   sim = EvoSim(world)
   viewer = EvoViewer(sim)
   # Don't call viewer.render() in headless environments
   ```

Sources: [README.md:146-159]()

## Extending Evolution Gym

### Adding New Environments

#### Environment Extension System

```mermaid
graph TD
    subgraph "Base Classes"
        GymEnv["gym.Env"]
        EvoGymBase["EvoGymBase"]
        BenchmarkBase["BenchmarkBase"]
    end
    
    subgraph "Custom Environment"
        CustomEnv["CustomEnvironment"]
        Init["__init__()"]
        Reset["reset()"]
        Step["step()"]
        Reward["calculate_reward()"]
    end
    
    subgraph "Registration"
        Register["register()"]
        EntryPoint["entry_point"]
        EnvID["environment_id"]
    end
    
    GymEnv --> EvoGymBase
    EvoGymBase --> BenchmarkBase
    EvoGymBase --> CustomEnv
    BenchmarkBase --> CustomEnv
    
    CustomEnv --> Init
    CustomEnv --> Reset
    CustomEnv --> Step
    CustomEnv --> Reward
    
    CustomEnv --> Register
    Register --> EntryPoint
    Register --> EnvID
```

To create a new environment:

1. Subclass `EvoGymBase` or `BenchmarkBase`:
   ```python
   from evogym.envs import EvoGymBase
   
   class MyNewEnvironment(EvoGymBase):
       def __init__(self, body, **kwargs):
           super().__init__(body=body, **kwargs)
           # Initialize environment-specific attributes
   
       def reset(self, **kwargs):
           # Reset environment state
           return observation, info
   
       def step(self, action):
           # Implement environment dynamics
           return observation, reward, terminated, truncated, info
   ```

2. Register your environment:
   ```python
   register(
       id='MyEnv-v0',
       entry_point='evogym.envs.my_module:MyNewEnvironment',
   )
   ```

For more details on creating custom environments, see [Creating Custom Environments](#3.3).

Sources: [README.md:93-95]()

### Creating Custom Robot Utilities

You can create utilities for generating robot designs:

1. Use the existing robot creation functions as examples (like `sample_robot` in `README.md`)
2. Create functions that return valid body and connection arrays:
   ```python
   def create_custom_robot(width, height):
       # Create body and connections arrays
       body = np.zeros((height, width), dtype=np.int)
       connections = []
       
       # Fill in the robot design
       # ...
       
       return body, connections
   ```

3. Test your designs in simple environments

For more details on robot utilities, see [Creating Robot Utilities](#6.3).

Sources: [README.md:74-95]()

### Modifying the Simulator

To modify the C++ simulator:

1. Make changes to files in the `evogym/simulator/` directory
2. Rebuild the extension with `pip install -e .`
3. Ensure comprehensive testing of your changes

## Contributing Guidelines

### Code Style

Follow these guidelines for code style:

- Python code should follow PEP 8
- C++ code should follow the existing style in the codebase
- Use meaningful variable and function names
- Include docstrings for public functions and classes

### Documentation

Update documentation when making changes:

- Update docstrings for modified functions
- Add examples for new features
- Update README.md or website documentation if necessary

### Pull Request Process

1. Fork the repository and create a feature branch
2. Make your changes and ensure tests pass
3. Submit a pull request with a clear description of the changes
4. Address review feedback and ensure CI tests pass

Sources: [README.md:161-173]()

---

