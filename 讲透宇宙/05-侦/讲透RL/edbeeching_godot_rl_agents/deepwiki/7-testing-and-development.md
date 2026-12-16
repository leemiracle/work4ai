<!-- source: DeepWiki mcp.deepwiki.com · repo edbeeching/godot_rl_agents · page 7 Testing and Development · fetched 2026-12-07 -->

# Testing and Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test-ci.yml](.github/workflows/test-ci.yml)
- [godot_rl/download_utils/from_hub.py](godot_rl/download_utils/from_hub.py)
- [godot_rl/wrappers/onnx/__init__.py](godot_rl/wrappers/onnx/__init__.py)
- [godot_rl/wrappers/onnx/stable_baselines_export.py](godot_rl/wrappers/onnx/stable_baselines_export.py)
- [scripts/get_all_examples_from_hub.sh](scripts/get_all_examples_from_hub.sh)
- [tests/benchmark_env.py](tests/benchmark_env.py)
- [tests/fixtures/test_rllib.yaml](tests/fixtures/test_rllib.yaml)
- [tests/test_action_space_preprocessor.py](tests/test_action_space_preprocessor.py)
- [tests/test_call_method.py](tests/test_call_method.py)
- [tests/test_godot_env.py](tests/test_godot_env.py)
- [tests/test_rllib.py](tests/test_rllib.py)
- [tests/test_sample_factory.py](tests/test_sample_factory.py)
- [tests/test_sb3_onnx_export.py](tests/test_sb3_onnx_export.py)
- [tests/test_sb3_training.py](tests/test_sb3_training.py)

</details>



This page provides an overview of the testing infrastructure, development tools, and performance benchmarking capabilities in Godot RL Agents. The system includes a comprehensive test suite that validates core functionality, framework integrations, and model export capabilities across multiple platforms and Python versions. For detailed information about specific aspects:

- Test Suite Architecture is covered in section 7.1
- Continuous Integration workflows are detailed in section 7.2
- Performance Benchmarking methodology is explained in section 7.3

## Testing System Architecture

The testing infrastructure ensures reliability across multiple operating systems (Ubuntu, Windows), Python versions (3.8, 3.9, 3.10.10), and RL frameworks. The test suite is organized into distinct test files that validate different aspects of the system, with framework-specific isolation due to dependency conflicts between `stable-baselines3`/`gymnasium` and `ray[rllib]`.

**Testing System Components**

```mermaid
flowchart TD
    subgraph "Test Files"
        TestGodotEnv["tests/test_godot_env.py<br/>GodotEnv core tests"]
        TestSB3Training["tests/test_sb3_training.py<br/>SB3 wrapper tests"]
        TestSB3ONNX["tests/test_sb3_onnx_export.py<br/>ONNX export verification"]
        TestRLlib["tests/test_rllib.py<br/>RLlib integration"]
        TestSF["tests/test_sample_factory.py<br/>Sample Factory tests"]
        TestActionSpace["tests/test_action_space_preprocessor.py<br/>ActionSpaceProcessor tests"]
        BenchmarkEnv["tests/benchmark_env.py<br/>Performance measurement"]
    end
    
    subgraph "Core Classes Under Test"
        GodotEnvClass["godot_rl.core.godot_env.GodotEnv"]
        ActionProc["godot_rl.core.utils.ActionSpaceProcessor"]
        SB3Wrapper["godot_rl.wrappers.stable_baselines_wrapper.StableBaselinesGodotEnv"]
        ONNXExport["godot_rl.wrappers.onnx.stable_baselines_export"]
    end
    
    subgraph "Test Infrastructure"
        Pytest["pytest framework"]
        Parametrize["@pytest.mark.parametrize"]
        SkipIf["@pytest.mark.skipif"]
        Fixtures["tests/fixtures/"]
    end
    
    TestGodotEnv --> GodotEnvClass
    TestSB3Training --> SB3Wrapper
    TestSB3ONNX --> ONNXExport
    TestActionSpace --> ActionProc
    
    Pytest --> TestGodotEnv
    Pytest --> TestSB3Training
    Pytest --> TestSB3ONNX
    
    Parametrize --> TestGodotEnv
    Parametrize --> TestSB3Training
    SkipIf --> TestRLlib
    SkipIf --> TestSF
    SkipIf --> TestSB3Training
    
    Fixtures --> TestRLlib
    
    CI[".github/workflows/test-ci.yml<br/>GitHub Actions CI"] --> Pytest
```

Sources: [.github/workflows/test-ci.yml](), [tests/test_godot_env.py](), [tests/test_sb3_training.py](), [tests/test_sb3_onnx_export.py](), [tests/test_rllib.py](), [tests/test_sample_factory.py](), [tests/test_action_space_preprocessor.py](), [tests/benchmark_env.py]()

## Core Component Tests

The unit tests validate the fundamental building blocks of the communication and wrapper system. These tests use `pytest.mark.parametrize` to run the same test logic across multiple example environments.

**GodotEnv Core Tests**

```mermaid
graph TB
    subgraph "test_godot_env.py Test Functions"
        TestIJ["test_env_ij(env_name, port, n_agents)"]
        TestJI["test_env_ji(env_name, port, n_agents)"]
    end
    
    subgraph "Tested Environments"
        BallChase["BallChase (16 agents)"]
        FPS["FPS (8 agents)"]
        JumperHard["JumperHard (16 agents)"]
        Racer["Racer (8 agents)"]
        FlyBy["FlyBy (16 agents)"]
    end
    
    subgraph "GodotEnv Class Methods"
        Reset["env.reset()"]
        Step["env.step(actions, order_ij)"]
        Close["env.close()"]
        ActionSpace["env.action_space"]
        NumEnvs["env.num_envs"]
    end
    
    TestIJ --> BallChase
    TestIJ --> FPS
    TestIJ --> JumperHard
    TestIJ --> Racer
    TestIJ --> FlyBy
    
    TestIJ --> Reset
    TestIJ --> Step
    TestIJ --> Close
    
    TestJI --> ActionSpace
    TestJI --> NumEnvs
    
    subgraph "Assertions"
        LenCheck["len(obs) == n_envs"]
        TypeCheck["isinstance(reward[0], float/int)"]
        BoolCheck["isinstance(term[0], bool)"]
        DictCheck["isinstance(info[0], dict)"]
    end
    
    Step --> LenCheck
    Step --> TypeCheck
    Step --> BoolCheck
    Step --> DictCheck
```

The `test_godot_env.py` file [tests/test_godot_env.py:6-42]() defines two test functions:
- `test_env_ij`: Tests with `order_ij=True` (actions ordered by environment index first)
- `test_env_ji`: Tests with `order_ij=False` (actions ordered by action dimension first)

Both tests verify that `GodotEnv` correctly:
1. Establishes TCP connection to Godot processes on specified ports
2. Returns observations, rewards, termination flags, and info dictionaries
3. Handles multiple parallel agents (8-16 agents per environment)
4. Maintains correct data types (float/int rewards, bool terminations, dict info)

**ActionSpaceProcessor Tests**

The `test_action_space_preprocessor.py` file [tests/test_action_space_preprocessor.py:7-38]() validates the `ActionSpaceProcessor` class, which converts complex action spaces (Tuple of Box/Discrete) into flattened single spaces. Test cases include:
- `Tuple([Box(-1, 1, shape=[7]), Box(-1, 1, shape=[11])])` - Multiple continuous spaces
- `Tuple([Box(-1, 1, shape=[7]), Discrete(2)])` - Mixed continuous and discrete
- `Tuple([Discrete(2), Discrete(2)])` - Multiple discrete spaces
- `Tuple([Discrete(2), Discrete(2), Box(-1, 1, shape=[11])])` - Complex mixed spaces

Sources: [tests/test_godot_env.py](), [tests/test_action_space_preprocessor.py](), [tests/test_call_method.py]()

## Framework Integration Tests

Each RL framework has dedicated tests that verify the wrapper layer and training workflow. These tests use conditional skip markers to handle dependency conflicts between frameworks.

**Framework Test Structure**

```mermaid
graph TB
    subgraph "test_sb3_training.py"
        SB3Skip["@pytest.mark.skipif(can_import('ray'))"]
        SB3Params["@pytest.mark.parametrize<br/>env_name, port, n_parallel"]
        SB3Test["test_sb3_training()"]
        SB3Func["stable_baselines_training(args, extras, n_steps=2)"]
    end
    
    subgraph "test_rllib.py"
        RLlibSkip["@pytest.mark.skipif(cant_import('ray'))"]
        RLlibTest["test_rllib_training()"]
        RLlibFunc["rllib_training(args, extras)"]
        RLlibConfig["tests/fixtures/test_rllib.yaml"]
    end
    
    subgraph "test_sample_factory.py"
        SFSkip["@pytest.mark.skipif(cant_import('sample_factory'))"]
        SFTest["test_sample_factory_training()"]
        SFFunc["sample_factory_training(args, extras)"]
    end
    
    SB3Skip --> SB3Test
    SB3Params --> SB3Test
    SB3Test --> SB3Func
    
    RLlibSkip --> RLlibTest
    RLlibTest --> RLlibFunc
    RLlibFunc --> RLlibConfig
    
    SFSkip --> SFTest
    SFTest --> SFFunc
    
    subgraph "Test Environments Matrix"
        Env1["BallChase (port 12000)"]
        Env2["FPS (port 12100)"]
        Env3["JumperHard (port 12200)"]
        Env4["Racer (port 12300)"]
        Env5["FlyBy (port 12400)"]
        Env6["3DCarParking (port 12600)"]
        Env7["AirHockey (port 12800)"]
        Env8["ItemSortingCart (port 13000)"]
        Env9["Ships (port 13200)"]
        Env10["DownFall (port 13400)"]
    end
    
    SB3Test --> Env1
    SB3Test --> Env2
    SB3Test --> Env3
    SB3Test --> Env4
    SB3Test --> Env5
    
    subgraph "Parallel Configurations"
        Par1["n_parallel=1"]
        Par2["n_parallel=2"]
        Par4["n_parallel=4"]
    end
    
    SB3Test --> Par1
    SB3Test --> Par2
    SB3Test --> Par4
```

**Stable Baselines3 Tests** ([tests/test_sb3_training.py:7-34]())

The SB3 test is parametrized across 10 environments and 3 parallel configurations (1, 2, 4), creating 30 test cases. It uses `@pytest.mark.skipif(can_import("ray"))` to skip when RLlib is installed. The test calls `stable_baselines_training()` with `n_steps=2` to verify minimal training functionality without full convergence.

**RLlib Tests** ([tests/test_rllib.py:6-15]())

Uses `@pytest.mark.skipif(cant_import("ray"))` to only run when RLlib is available. Loads configuration from `tests/fixtures/test_rllib.yaml` [tests/fixtures/test_rllib.yaml:1-40](), which defines PPO hyperparameters, stop criteria (100 timesteps), and environment settings.

**Sample Factory Tests** ([tests/test_sample_factory.py:6-18]())

Tests Sample Factory integration by passing command-line arguments including `--train_for_env_steps=1000` and `--device=cpu` to ensure CPU-only testing.

Sources: [tests/test_sb3_training.py](), [tests/test_rllib.py](), [tests/test_sample_factory.py](), [tests/fixtures/test_rllib.yaml]()

## ONNX Export Verification

The ONNX export tests validate that trained PyTorch models can be correctly converted to ONNX format for deployment in Godot, ensuring output equivalence between PyTorch and ONNX inference.

**ONNX Export Test Workflow**

```mermaid
graph TB
    subgraph "test_sb3_onnx_export.py:test_pytorch_vs_onnx()"
        TestFunc["test_pytorch_vs_onnx(env_name, port)"]
        CreateEnv["StableBaselinesGodotEnv(env_path, port)"]
        CreatePPO["PPO('MultiInputPolicy', env, n_steps=32)"]
        Export["export_model_as_onnx(ppo, f'{env_name}_tmp.onnx')"]
        Verify["verify_onnx_export(ppo, f'{env_name}_tmp.onnx')"]
        Cleanup["os.remove(f'{env_name}_tmp.onnx')"]
    end
    
    TestFunc --> CreateEnv
    CreateEnv --> CreatePPO
    CreatePPO --> Export
    Export --> Verify
    Verify --> Cleanup
    
    subgraph "export_model_as_onnx() Components"
        OnnxablePolicy["OnnxablePolicy(torch.nn.Module)"]
        Forward["forward(obs, state_ins)"]
        ForwardPPO["forward_ppo(obs, state_ins)"]
        ForwardSAC["forward_sac(observation, state_ins)"]
        TorchExport["torch.onnx.export(opset_version=17)"]
    end
    
    Export --> OnnxablePolicy
    OnnxablePolicy --> Forward
    Forward --> ForwardPPO
    Forward --> ForwardSAC
    OnnxablePolicy --> TorchExport
    
    subgraph "verify_onnx_export() Process"
        LoadONNX["onnx.load(onnx_model_path)"]
        CheckModel["onnx.checker.check_model()"]
        CreateSession["ort.InferenceSession()"]
        SampleObs["ppo.observation_space.sample()"]
        RunSB3["sb3_model(obs2, deterministic=True)"]
        RunORT["ort_sess.run()"]
        Compare["np.allclose(action_sb3, action_onnx, atol=1e-5)"]
    end
    
    Verify --> LoadONNX
    LoadONNX --> CheckModel
    CheckModel --> CreateSession
    CreateSession --> SampleObs
    SampleObs --> RunSB3
    SampleObs --> RunORT
    RunSB3 --> Compare
    RunORT --> Compare
```

**Export Functions** ([godot_rl/wrappers/onnx/stable_baselines_export.py:48-102]())

The `export_model_as_onnx()` function creates an `OnnxablePolicy` wrapper [godot_rl/wrappers/onnx/stable_baselines_export.py:6-45]() that extracts the policy network components and exports them with:
- Input names: observation keys + `"state_ins"`
- Output names: `"output"`, `"state_outs"`
- Dynamic axes for batch processing
- ONNX opset version 17

**Verification Functions** ([godot_rl/wrappers/onnx/stable_baselines_export.py:104-136]())

The `verify_onnx_export()` function runs 10 test iterations comparing PyTorch and ONNX inference:
1. Samples random observations from `ppo.observation_space`
2. Runs inference with SB3 policy: `sb3_model(obs2, deterministic=True)`
3. Runs inference with ONNX runtime: `ort_sess.run()`
4. Asserts output equivalence: `np.allclose(action_sb3, action_onnx, atol=1e-5)`

The verification skips Discrete/MultiDiscrete action spaces since ONNX outputs action logits while SB3 outputs discrete action indices.

Sources: [tests/test_sb3_onnx_export.py](), [godot_rl/wrappers/onnx/stable_baselines_export.py]()

## Performance Benchmarking

The `benchmark_env.py` script measures environment throughput in interactions per second (IPS) across different framerate configurations. Framerate settings control simulation speed: lower values = faster simulation = higher IPS.

**Benchmark Script Structure**

```mermaid
graph TB
    subgraph "benchmark_env.py Main Loop"
        Config["Configuration<br/>N_STEPS=100<br/>show_window=False<br/>env_path='ball_chase.x86_64'"]
        Framerates["framerates = [1, 2, 5, 10, 15, 20, 30, 60, 120, 240, 480]"]
        Ports["ports = range(12008, 12008+len(framerates))"]
    end
    
    Config --> Framerates
    Framerates --> Ports
    
    subgraph "For Each Framerate"
        CreateEnv["GodotEnv(env_path, port, framerate, show_window)"]
        Reset["env.reset()"]
        GetNumEnvs["n_envs = env.num_envs"]
        StartTimer["start = time.time()"]
        
        subgraph "Inner Loop: N_STEPS iterations"
            SampleActions["actions = [action_space.sample() for _ in range(n_envs)]"]
            Step["env.step(actions)"]
        end
        
        CalcIPS["ips = (N_STEPS * n_envs) / (time.time() - start)"]
        StoreResult["results[framerate] = ips"]
        CloseEnv["env.close()"]
    end
    
    Ports --> CreateEnv
    CreateEnv --> Reset
    Reset --> GetNumEnvs
    GetNumEnvs --> StartTimer
    StartTimer --> SampleActions
    SampleActions --> Step
    Step --> CalcIPS
    CalcIPS --> StoreResult
    StoreResult --> CloseEnv
    
    subgraph "Output"
        PrintResults["Print: 'Average IPS of {ips} at framerate of {framerate}'"]
    end
    
    CloseEnv --> PrintResults
```

**Benchmark Workflow** ([tests/benchmark_env.py:11-57]())

The script iterates through framerate values from 1 (fastest) to 480 (slowest):
1. Creates `GodotEnv` with `show_window=False` for each framerate on a unique port
2. Runs `N_STEPS=100` steps with random actions sampled from `action_space`
3. Calculates IPS: `total_steps / elapsed_time` where `total_steps = N_STEPS * n_envs`
4. Stores results in dictionary: `results[framerate] = ips`
5. Prints performance summary for each configuration

The benchmark measures raw environment throughput without RL algorithm overhead. For more details on performance analysis and typical IPS ranges, see section 7.3.

Sources: [tests/benchmark_env.py]()

## CI/CD Infrastructure Overview

Godot RL Agents uses GitHub Actions for continuous integration, running separate test jobs for different framework configurations to handle dependency conflicts. The complete CI/CD implementation is detailed in section 7.2.

**CI Job Matrix**

| Job Name | OS | Python Versions | Frameworks | Install Command |
|----------|-------|----------------|------------|-----------------|
| `tests_ubuntu` | ubuntu-latest | 3.8, 3.9, 3.10.10 | SB3, Sample Factory | `pip install .[test,sf]` |
| `tests_windows` | windows-latest | 3.8, 3.9, 3.10.10 | SB3 only | `pip install .[test]` |
| `tests_ubuntu_rllib` | ubuntu-latest | 3.8, 3.9, 3.10.10 | RLlib | `pip uninstall -y stable-baselines3 gymnasium`<br/>`pip install "ray[rllib]<=2.38.0"` |
| `tests_windows_rllib` | windows-latest | 3.8, 3.9, 3.10.10 | RLlib | `pip uninstall -y stable-baselines3 gymnasium`<br/>`pip install "ray[rllib]<=2.38.0"` |

**Key CI Configuration Details**

The RLlib test jobs [.github/workflows/test-ci.yml:77-80]() explicitly uninstall `stable-baselines3` and `gymnasium` before installing `ray[rllib]` to prevent dependency conflicts. This separation ensures that:
- SB3/Sample Factory tests run with `gymnasium` (VecEnv interface)
- RLlib tests run with `ray[rllib]` (VectorEnv interface)
- Tests never execute in an incompatible environment

All jobs execute:
1. `actions/checkout@v3` - Clone repository
2. `actions/setup-python@v4` - Install Python version
3. `make download_examples` - Download test environments via `gdrl.env_from_hub`
4. `make test` - Run `pytest tests/`

Sources: [.github/workflows/test-ci.yml]()

## Running Tests Locally

To run the test suite locally:

1. Install the package with test dependencies:
```bash
pip install .[test]  # For SB3 tests
pip install .[test,sf]  # To include Sample Factory tests
```

2. Download the example environments:
```bash
make download_examples
```
or manually:
```bash
gdrl.env_from_hub -r edbeeching/godot_rl_BallChase
# Repeat for other environments
```

3. Run the tests:
```bash
make test
```
or directly with pytest:
```bash
pytest tests/
```

For running specific tests:
```bash
pytest tests/test_godot_env.py
pytest tests/test_sb3_training.py -v
```

## Writing New Tests

When developing new features for Godot RL Agents, follow these testing guidelines:

1. Use pytest parametrization for testing with multiple configurations:
```python
@pytest.mark.parametrize(
    "env_name,port",
    [
        ("BallChase", 12008),
        ("FPS", 12009),
        # Add more environments as needed
    ],
)
def test_function(env_name, port):
    # Test implementation
```

2. Use conditional skip markers when dependencies are optional:
```python
@pytest.mark.skipif(cant_import("ray"), reason="ray[rllib] is not available")
def test_rllib_function():
    # Test implementation
```

3. For benchmarks, test with different framerate settings to understand performance characteristics.

4. When testing model exports, verify both export success and output equivalence.

## Benchmarking Best Practices

When benchmarking Godot RL Agents:

1. Test with multiple framerate settings (lower = faster simulation)
2. Measure baseline performance with simple environments first
3. Consider both training throughput (steps per second) and inference performance
4. Compare performance across different hardware configurations when possible
5. For training benchmarks, use the `--speedup` parameter to accelerate environment execution
6. For deployment benchmarks, test ONNX models directly in Godot

The following table shows typical performance ranges for different environment complexities:

| Environment Complexity | Typical IPS Range (CPU) | Factors Affecting Performance |
|------------------------|-------------------------|------------------------------|
| Simple (e.g., BallChase) | 500-2000 | Observation size, action space size |
| Medium (e.g., FPS, Racer) | 100-500 | Physics complexity, scene size |
| Complex (e.g., 3DCarParking) | 50-200 | Rendering complexity, NPC count |

Sources: [tests/benchmark_env.py]()

---

