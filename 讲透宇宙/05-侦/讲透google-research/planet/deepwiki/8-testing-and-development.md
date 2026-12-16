<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/planet · page 8 Testing and Development · fetched 2026-11-24 -->

# Testing and Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [planet/scripts/test_planet.py](planet/scripts/test_planet.py)
- [planet/tools/test_overshooting.py](planet/tools/test_overshooting.py)

</details>



This document covers the testing infrastructure and development tools for the PlaNet system. It provides guidance on running tests, understanding the test structure, and using development utilities. For configuration details that affect testing, see [Configuration System](#2). For monitoring and debugging during development, see [Monitoring and Summaries](#4.2).

## Test Infrastructure Overview

PlaNet includes a comprehensive testing framework that validates both core functionality and integration across different environment configurations. The test suite is designed to catch regressions in model training, environment handling, and the overall system pipeline.

## Test Architecture

```mermaid
graph TD
    A["PlanetTest"] --> B["test_dummy_isolate_none"]
    A --> C["test_dummy_isolate_thread"] 
    A --> D["test_dummy_isolate_process"]
    A --> E["test_dm_control_isolate_none"]
    A --> F["test_dm_control_isolate_thread"]
    A --> G["test_dm_control_isolate_process"]
    
    H["OvershootingTest"] --> I["test_example"]
    H --> J["test_nested"]
    
    K["_MockCell"] --> L["_transition"]
    K --> M["_posterior"]
    K --> N["state_size"]
    
    B --> O["train.main"]
    C --> O
    D --> O
    E --> O
    F --> O
    G --> O
    
    I --> P["overshooting"]
    J --> P
    
    style A fill:#f9f9f9
    style H fill:#f9f9f9
    style K fill:#e8f4f8
```

**Sources:** [planet/scripts/test_planet.py:31-131](), [planet/tools/test_overshooting.py:54-121]()

## Test Categories

### Integration Tests

The main integration tests are located in `PlanetTest` class and validate end-to-end functionality:

| Test Method | Environment | Isolation Mode | Purpose |
|-------------|-------------|----------------|---------|
| `test_dummy_isolate_none` | dummy | none | Basic functionality without isolation |
| `test_dummy_isolate_thread` | dummy | thread | Thread-based environment isolation |
| `test_dummy_isolate_process` | dummy | process | Process-based environment isolation |
| `test_dm_control_isolate_none` | cup_catch | none | DeepMind Control Suite integration |
| `test_dm_control_isolate_thread` | cup_catch | thread | DM Control with thread isolation |
| `test_dm_control_isolate_process` | cup_catch | process | DM Control with process isolation |

Each test follows the same pattern:
- Creates an `args` object using `tools.AttrDict`
- Sets up minimal configuration with `config='debug'`
- Limits training to 30 steps with `max_steps=30`
- Executes via `train.main(args)`

**Sources:** [planet/scripts/test_planet.py:33-127]()

### Unit Tests

Unit tests focus on specific algorithmic components:

#### Overshooting Tests
The `OvershootingTest` class validates the overshooting functionality used in model training:

```mermaid
graph TD
    A["OvershootingTest"] --> B["test_example"]
    A --> C["test_nested"]
    
    B --> D["_MockCell"]
    C --> D
    
    D --> E["_transition: prev_state + prev_action"]
    D --> F["_posterior: return ground truth obs"]
    D --> G["state_size: obs dimensions"]
    
    B --> H["overshooting function"]
    C --> H
    
    H --> I["prior states"]
    H --> J["posterior states"] 
    H --> K["mask tensor"]
    
    style D fill:#e8f4f8
    style H fill:#f0f8ff
```

The `_MockCell` provides a simplified state-space model for testing where:
- Transition function adds action to observation
- Posterior function returns ground truth observation
- Supports both scalar and collection inputs

**Sources:** [planet/tools/test_overshooting.py:25-52](), [planet/tools/test_overshooting.py:56-118]()

## Test Configuration

All tests use standardized configuration patterns:

```python
args = tools.AttrDict(
    logdir=self.get_temp_dir(),    # Temporary directory for outputs
    num_runs=1,                    # Single run for testing
    config='debug',                # Debug configuration
    params=tools.AttrDict(
        task='dummy',              # Environment task
        isolate_envs='none',       # Isolation strategy
        max_steps=30),             # Minimal training steps
    ping_every=0,                  # Disable periodic pinging
    resume_runs=False)             # Always start fresh
```

The `debug` configuration is specifically designed for testing with:
- Reduced model complexity
- Faster training iterations
- Minimal resource requirements

**Sources:** [planet/scripts/test_planet.py:34-43]()

## Development Environment

The codebase includes standard Python development files:

### Version Control
The `.gitignore` file excludes common Python artifacts:
- `__pycache__/` directories
- Compiled Python files (`*.py[cod]`)
- Package build artifacts (`*.egg-info`, `/dist`)
- MuJoCo log files (`MUJOCO_LOG.TXT`)

**Sources:** [.gitignore:1-6]()

### Path Management
Tests handle Python path configuration for proper module imports:

```python
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__)))))
```

This ensures the `planet` package is available during test execution regardless of the current working directory.

**Sources:** [planet/scripts/test_planet.py:22-23]()

## Test Execution Flow

```mermaid
sequenceDiagram
    participant T as "Test Runner"
    participant PT as "PlanetTest"
    participant TM as "train.main"
    participant C as "Configuration"
    participant E as "Environment"
    
    T->>PT: Execute test method
    PT->>PT: Create args with AttrDict
    PT->>TM: Call train.main(args)
    TM->>C: Load debug configuration
    TM->>E: Initialize environment
    E->>TM: Return environment instance
    TM->>TM: Run training for max_steps
    TM->>PT: Complete/SystemExit
    PT->>T: Test passes/fails
```

Each test catches `SystemExit` exceptions since the training script calls `sys.exit()` upon completion. This allows tests to validate that training runs successfully without terminating the test process.

**Sources:** [planet/scripts/test_planet.py:44-47]()

The testing infrastructure provides confidence in system reliability while maintaining fast execution times suitable for continuous integration workflows.

---

