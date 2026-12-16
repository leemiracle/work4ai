<!-- source: DeepWiki mcp.deepwiki.com · repo Kautenja/gym-super-mario-bros · page 8 Testing · fetched 2026-12-07 -->

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gym_super_mario_bros/tests/test_registration.py](gym_super_mario_bros/tests/test_registration.py)
- [gym_super_mario_bros/tests/test_smv_env.py](gym_super_mario_bros/tests/test_smv_env.py)

</details>



This page documents the testing methodology and available tests in the gym-super-mario-bros package. The package employs a systematic approach to ensure all registered environments work correctly and behave as expected.

## Overview

The gym-super-mario-bros package uses Python's built-in `unittest` framework to test its functionality. The tests focus on two main areas:

1. **Environment Registration Tests** - Verify that all registered environments can be created and function correctly
2. **Environment Input Validation Tests** - Ensure the environment classes properly validate constructor arguments

```mermaid
flowchart TD
    A["Testing System"] --> B["Environment Registration Tests"]
    A --> C["Environment Input Validation Tests"]
    
    B --> D["Base Environment Tests"]
    B --> E["Specific Level Tests"]
    B --> F["Random Stage Tests"]
    
    C --> G["ROM Mode Validation"]
    C --> H["World/Stage Bounds Validation"]
    C --> I["Type Validation"]
    
    D --> J["SuperMarioBros-v*"]
    D --> K["SuperMarioBros2-v*"]
    
    E --> L["SuperMarioBros-W-S-v*"]
    
    F --> M["SuperMarioBrosRandomStages-v*"]
    F --> N["Subset Selection Tests"]
```

Sources: [gym_super_mario_bros/tests/test_registration.py:1-414](), [gym_super_mario_bros/tests/test_smv_env.py:1-91]()

## Test Structure

The tests are organized into test cases that inherit from Python's `unittest.TestCase` class. The project uses a hierarchical approach to test organization:

```mermaid
classDiagram
    class TestCase {
        <<unittest>>
        +setUp()
        +tearDown()
        +assertEqual()
        +assertRaises()
        +...()
    }
    
    class ShouldMakeEnv {
        +coins: int
        +flag_get: bool
        +life: int
        +world: int
        +score: int
        +stage: int
        +time: int
        +x_pos: int
        +env_id: str|list
        +seed: int
        +stages: list
        +_test_env(env_id, stages)
        +test()
    }
    
    class ShouldMakeSuperMarioBros {
        +env_id: list
    }
    
    class ShouldMakeSuperMarioBrosRandomStages {
        +seed: int
        +time: int
        +world: int
        +stage: int
        +env_id: list
    }
    
    class ShouldStepGameEnv {
        +test()
    }
    
    class ShouldStepStageEnv {
        +test()
    }
    
    TestCase <|-- ShouldMakeEnv
    TestCase <|-- ShouldStepGameEnv
    TestCase <|-- ShouldStepStageEnv
    ShouldMakeEnv <|-- ShouldMakeSuperMarioBros
    ShouldMakeEnv <|-- ShouldMakeSuperMarioBrosRandomStages
    ShouldMakeEnv <|-- ShouldMakeSuperMarioBros_W_S
    
    class ShouldMakeSuperMarioBros_W_S {
        +world: int
        +stage: int
        +env_id: list
    }
    
    class ValidationTests {
        +test()
    }
    
    TestCase <|-- ValidationTests
```

Sources: [gym_super_mario_bros/tests/test_registration.py:6-54](), [gym_super_mario_bros/tests/test_smv_env.py:6-48]()

## Environment Registration Tests

The environment registration tests verify that all registered environments can be created and function correctly. These tests are based on a common base class `ShouldMakeEnv` that defines expected initial state values and a method to test environment creation and basic functionality.

### Base Test Class

The `ShouldMakeEnv` class serves as a template for testing environment creation and basic functionality:

```python
class ShouldMakeEnv:
    # Expected initial state values
    coins = 0
    flag_get = False
    life = 2
    world = 1
    score = 0
    stage = 1
    time = 400
    x_pos = 40
    env_id = None
    seed = None
    stages = None

    def _test_env(self, env_id, stages):
        # Create environment, reset it, take a step, and verify the state
        ...
```

Sources: [gym_super_mario_bros/tests/test_registration.py:6-54]()

### Test Coverage

The registration tests cover all available environment variants:

| Test Class | Environment IDs | Description |
|------------|----------------|-------------|
| `ShouldMakeSuperMarioBros` | `SuperMarioBros-v0` through `v3` | Tests all versions of the standard game environment |
| `ShouldMakeSuperMarioBrosRandomStages` | `SuperMarioBrosRandomStages-v0` through `v3` | Tests the random stages environment |
| `ShouldMakeSuperMarioBrosLostLevels` | `SuperMarioBros2-v0` and `v1` | Tests the Lost Levels environments |
| `ShouldMakeSuperMarioBros_W_S` | `SuperMarioBros-W-S-v0` through `v3` | Tests stage-specific environments (W=world, S=stage) |
| `ShouldMakeSuperMarioBrosRandomStagesSubset` | `SuperMarioBrosRandomStages-v0` through `v3` | Tests random stages with subset selection |

Each test verifies:
1. Environment creation via the `make` function
2. Environment initialization via `reset`
3. State correctness after taking the first action
4. Proper cleanup via `close`

Sources: [gym_super_mario_bros/tests/test_registration.py:56-414]()

### Common Test Pattern

The test classes follow a common pattern:

```mermaid
sequenceDiagram
    participant TC as "Test Case"
    participant MF as "make()"
    participant Env as "Environment"
    
    TC->>MF: make(env_id, stages)
    MF-->>TC: env
    TC->>Env: reset(seed)
    Env-->>TC: initial observation
    TC->>Env: step(0)
    Env-->>TC: (observation, reward, done, info)
    TC->>TC: assert state values
    TC->>Env: close()
```

Sources: [gym_super_mario_bros/tests/test_registration.py:31-46]()

## Environment Input Validation Tests

The input validation tests ensure that the environment classes properly validate their constructor arguments and raise appropriate exceptions for invalid inputs.

### ROM Mode Validation

Tests that verify the environment raises a `ValueError` when an invalid ROM mode is provided:

```python
class ShouldRaiseErrorOnInvalidRomMode(TestCase):
    def test(self):
        self.assertRaises(ValueError, SuperMarioBrosEnv, rom_mode=-1)
        self.assertRaises(ValueError, SuperMarioBrosEnv, rom_mode=5)
        # Also test with lost_levels=True
        ...
```

Sources: [gym_super_mario_bros/tests/test_smv_env.py:6-12]()

### World and Stage Validation

Tests that verify the environment validates world and stage parameters:

1. **Type Validation** - Ensures parameters are of the correct type
2. **Bounds Validation** - Ensures parameters are within valid ranges

```python
class ShouldRaiseErrorOnInvalidTypeWorld(TestCase):
    def test(self):
        self.assertRaises(TypeError, SuperMarioBrosEnv, target=('foo', 1))

class ShouldRaiseErrorOnBelowBoundsWorld(TestCase):
    def test(self):
        self.assertRaises(ValueError, SuperMarioBrosEnv, target=(0, 1))
        ...
```

Sources: [gym_super_mario_bros/tests/test_smv_env.py:19-50]()

## Environment Functionality Tests

These tests verify that the environments behave as expected when stepping through them:

```python
class ShouldStepGameEnv(TestCase):
    def test(self):
        env = SuperMarioBrosEnv()
        self.assertFalse(env.unwrapped.is_single_stage_env)
        env.reset()
        s, r, d, i = env.step(0)
        # Assert state values
        ...
```

Sources: [gym_super_mario_bros/tests/test_smv_env.py:53-90]()

## Test Execution

Tests can be run using Python's unittest framework. From the project root directory:

```bash
# Run all tests
python -m unittest discover

# Run specific test file
python -m unittest gym_super_mario_bros.tests.test_registration
python -m unittest gym_super_mario_bros.tests.test_smv_env
```

## Test Coverage Analysis

The testing system provides comprehensive coverage for:

```mermaid
graph TD
    subgraph "Test Coverage Areas"
        A["Environment Creation"]
        B["Parameter Validation"]
        C["Initial State Verification"]
        D["Basic Functionality"]
    end
    
    subgraph "Environment Types"
        E["Standard Game Environments"]
        F["Stage-specific Environments"]
        G["Random Stage Environments"]
        H["Lost Levels Environments"]
    end
    
    A --> E
    A --> F
    A --> G
    A --> H
    
    B --> I["ROM Mode"]
    B --> J["World/Stage"]
    B --> K["Parameter Types"]
    
    C --> L["Initial State Values"]
    
    D --> M["Reset Behavior"]
    D --> N["Step Function"]
    D --> O["Info Dictionary"]
```

Sources: [gym_super_mario_bros/tests/test_registration.py:1-414](), [gym_super_mario_bros/tests/test_smv_env.py:1-91]()

## Conclusion

The testing system for gym-super-mario-bros ensures that:

1. All registered environments can be created successfully
2. Environment parameters are properly validated
3. Game state information is correctly initialized and updated
4. Basic environment functionality (reset, step, close) works as expected

These tests help maintain the reliability and stability of the environments, ensuring they provide a consistent interface for reinforcement learning agents.

---

