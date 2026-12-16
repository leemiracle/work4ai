<!-- source: DeepWiki mcp.deepwiki.com · repo stepjam/RLBench · page 8 Development · fetched 2026-11-13 -->

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/task_tests.yml](.github/workflows/task_tests.yml)
- [.github/workflows/unit_tests.yml](.github/workflows/unit_tests.yml)
- [setup.py](setup.py)
- [tests/unit/test_environment.py](tests/unit/test_environment.py)

</details>



This page provides technical information for developers contributing to RLBench. It covers development environment setup, testing infrastructure, continuous integration workflows, and domain randomization. For task creation, refer to [Task Builder](#7.2), and for dataset generation, see [Dataset Generator](#7.1).

## Development Environment Setup

To set up a development environment for RLBench, install the package with development dependencies.

```bash
pip install -e ".[gym,dev]"
```

This installs RLBench in development mode with the optional dependencies for gym integration and development/testing tools.

```mermaid
graph TD
    subgraph "Development Dependencies"
        RLBench --> PyRep["PyRep (GitHub repo)"]
        RLBench --> NumPy["numpy"]
        RLBench --> Pillow["Pillow"]
        RLBench --> PyQuaternion["pyquaternion"]
        RLBench --> SciPy["scipy"]
        RLBench --> Natsort["natsort"]
        RLBench -- "dev extra" --> PyTest["pytest"]
        RLBench -- "gym extra" --> Gymnasium["gymnasium==1.0.0a2"]
    end
```

Sources: [setup.py:26-47]()

## Testing Infrastructure

RLBench uses pytest for testing. The test suite is divided into unit tests and task-specific tests.

### Test Organization

```mermaid
graph TD
    Tests --> UnitTests["Unit Tests (/tests/unit)"]
    Tests --> TaskTests["Task Tests (/tests/demos)"]
    
    UnitTests --> EnvTests["Environment Tests"]
    UnitTests --> ActionTests["Action Mode Tests"]
    UnitTests --> ObsTests["Observation Tests"]
    
    TaskTests --> TaskDemos["Task Demonstration Tests"]
```

### Unit Tests

Unit tests verify the core functionality of RLBench components including:

1. Environment initialization, task loading, and reset operations
2. Action mode functionality (JointVelocity, JointPosition, EndEffectorPose, etc.)
3. Observation system configuration and output
4. Task environment interactions and success conditions

The `TestEnvironment` class in `test_environment.py` contains test methods for various environment functionalities:

| Test Method | Purpose |
|-------------|---------|
| `test_get_task` | Tests task initialization |
| `test_reset` | Tests environment reset functionality |
| `test_get_all_camera_observations` | Tests camera observations configuration |
| `test_step` | Tests environment step functionality |
| `test_get_demos` | Tests demonstration loading |
| `test_action_mode_*` | Tests different action modes (joint velocity, position, etc.) |
| `test_swap_arm` | Tests arm swapping functionality |

Sources: [tests/unit/test_environment.py:19-359]()

### Running Tests Locally

To run the unit tests locally:

```bash
pytest -v tests/unit
```

To run the task tests:

```bash
pytest -v tests/demos
```

For faster test execution with parallel testing:

```bash
pip install pytest-xdist
pytest -v -n auto tests/unit
```

## Continuous Integration

RLBench uses GitHub Actions for continuous integration to automatically run tests when changes are pushed or pull requests are created.

### GitHub Actions Workflows

```mermaid
graph TD
    subgraph "GitHub Actions CI System"
        Trigger["Trigger:\n- push\n- pull_request\n- workflow_dispatch"] --> Workflows
        Workflows --> UnitWorkflow["Unit Tests Workflow"]
        Workflows --> TaskWorkflow["Task Tests Workflow"]
    end
    
    subgraph "Test Environment Setup"
        Setup["Setup Ubuntu 20.04 with DISPLAY=:0"] --> InstallDeps["Install:\n- xvfb\n- Qt dependencies"]
        InstallDeps --> SetupDisplay["Start Xvfb display"]
        SetupDisplay --> InstallSim["Download and extract CoppeliaSim"]
        InstallSim --> ConfigEnv["Configure environment variables:\n- COPPELIASIM_ROOT\n- LD_LIBRARY_PATH\n- QT_QPA_PLATFORM_PLUGIN_PATH"]
        ConfigEnv --> InstallRLBench["Install RLBench with [gym,dev]"]
        InstallRLBench --> InstallTestTools["Install pytest-xdist"]
    end
    
    UnitWorkflow --> Setup
    TaskWorkflow --> Setup
    
    InstallTestTools --> RunUnitTests["Run: pytest -v -n auto tests/unit"]
    InstallTestTools --> RunTaskTests["Run: pytest -v -n auto tests/demos"]
    
    UnitWorkflow -.-> RunUnitTests
    TaskWorkflow -.-> RunTaskTests
```

The CI workflows set up the necessary environment for testing:

1. Install system dependencies (xvfb, Qt)
2. Configure a virtual display
3. Download and extract CoppeliaSim
4. Set up environment variables
5. Install RLBench with development dependencies
6. Run tests in parallel

Sources: [.github/workflows/unit_tests.yml:1-43](), [.github/workflows/task_tests.yml:1-43]()

## Development Best Practices

### Test Coverage

When adding new features to RLBench, ensure they are covered by appropriate tests:

1. For new action modes: Add tests verifying correct behavior with different action inputs
2. For observation changes: Add tests ensuring observation dimensions and types are correct
3. For robot interactions: Test both success and failure cases

### Example: Testing Action Modes

The following pattern is used to test action modes:

1. Initialize the environment with the specific action mode
2. Reset the environment
3. Execute actions
4. Verify the robot state matches expectations

```python
def test_action_mode_X():
    # 1. Create task with specific action mode
    task = get_task(TaskClass, ActionModeClass())
    
    # 2. Reset environment
    _, obs = task.reset()
    
    # 3. Execute actions
    new_action = [...] # Define test action
    obs, reward, term = task.step(new_action)
    
    # 4. Verify expectations
    assert_close(expected_value, actual_value)
```

## Domain Randomization

Domain randomization is implemented to make trained policies more robust and aid in sim-to-real transfer. For details, see [Domain Randomization](#8.2).

## Custom Task Development

When developing custom tasks for RLBench:

1. Create a class that inherits from `Task`
2. Implement required methods: `init_task()`, `init_episode()`, `variation_count()` 
3. Register success conditions with `register_success_conditions()`
4. Add unit tests to verify behavior

For detailed guidance on task creation, refer to [Task System](#3.1) and [Example Tasks](#3.4).

## Adding New Action Modes

To extend RLBench with custom action modes:

1. Subclass `ArmActionMode` or `GripperActionMode`
2. Implement required methods:
   - `action(scene, action)`
   - `action_shape(scene)`
   - `action_bounds()`
3. Add unit tests for the new action mode

See [Action Mode System](#5.1) for detailed architecture information.

## CoppeliaSim Integration for Development

RLBench uses PyRep to interface with CoppeliaSim. When developing, ensure:

1. CoppeliaSim environment variables are correctly set
2. The version of CoppeliaSim is compatible (V4.1.0 recommended)
3. PyRep is correctly installed from the specified GitHub repository

For integration details, see [PyRep Integration](#2.3).

---

