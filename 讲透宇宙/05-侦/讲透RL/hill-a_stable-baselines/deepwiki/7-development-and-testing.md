<!-- source: DeepWiki mcp.deepwiki.com · repo hill-a/stable-baselines · page 7 Development and Testing · fetched 2026-11-13 -->

# Development and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.travis.yml](.travis.yml)
- [Dockerfile](Dockerfile)
- [Makefile](Makefile)
- [docs/guide/install.rst](docs/guide/install.rst)
- [scripts/build_docker.sh](scripts/build_docker.sh)
- [scripts/run_docker_cpu.sh](scripts/run_docker_cpu.sh)
- [scripts/run_docker_gpu.sh](scripts/run_docker_gpu.sh)
- [stable_baselines/gail/model.py](stable_baselines/gail/model.py)
- [stable_baselines/her/her.py](stable_baselines/her/her.py)
- [tests/test_atari.py](tests/test_atari.py)
- [tests/test_continuous.py](tests/test_continuous.py)
- [tests/test_identity.py](tests/test_identity.py)
- [tests/test_lstm_policy.py](tests/test_lstm_policy.py)
- [tests/test_save.py](tests/test_save.py)

</details>



This document covers the development workflow, testing infrastructure, and continuous integration system for stable-baselines. It explains how the project ensures code quality through comprehensive testing, automated validation, and containerized development environments.

For information about the actual algorithms being tested, see [Core Algorithms](#3). For details about policy networks used in tests, see [Policy Networks](#4). For environment management during testing, see [Environment Management](#5).

## Testing Architecture

The stable-baselines testing system is built around specialized test environments and comprehensive validation suites that verify algorithm implementations across different scenarios.

### Core Testing Infrastructure

```mermaid
graph TB
    subgraph "Test Environments"
        IdentityEnv["IdentityEnv<br/>Discrete Actions"]
        IdentityEnvBox["IdentityEnvBox<br/>Continuous Actions"]
        CartPoleNoVelEnv["CartPoleNoVelEnv<br/>Memory Required"]
        AtariEnv["Atari Environments<br/>Complex Visual"]
    end
    
    subgraph "Test Categories"
        TestIdentity["test_identity.py<br/>Algorithm Learning"]
        TestContinuous["test_continuous.py<br/>Continuous Control"]
        TestSave["test_save.py<br/>Model Persistence"]
        TestLSTM["test_lstm_policy.py<br/>Recurrent Policies"]
        TestAtari["test_atari.py<br/>Visual Learning"]
    end
    
    subgraph "Algorithm Classes"
        OnPolicy["A2C, ACER, ACKTR<br/>PPO1, PPO2, TRPO"]
        OffPolicy["DQN, DDPG, SAC, TD3"]
        Extensions["GAIL, HER"]
    end
    
    IdentityEnv --> TestIdentity
    IdentityEnvBox --> TestContinuous
    CartPoleNoVelEnv --> TestLSTM
    AtariEnv --> TestAtari
    
    TestIdentity --> OnPolicy
    TestIdentity --> OffPolicy
    TestContinuous --> OffPolicy
    TestSave --> OnPolicy
    TestSave --> OffPolicy
    TestLSTM --> OnPolicy
    TestAtari --> OnPolicy
    TestAtari --> OffPolicy
    
    OnPolicy --> Extensions
    OffPolicy --> Extensions
```

The testing architecture uses purpose-built environments to validate different aspects of algorithm functionality. The `IdentityEnv` class provides a simple learning task where algorithms must learn to output the observation as the action, serving as a basic sanity check for all implementations.

Sources: [tests/test_identity.py:1-137](), [tests/test_continuous.py:1-173](), [stable_baselines/common/identity_env.py:6-12]()

### Algorithm Validation Pipeline

```mermaid
graph LR
    subgraph "Test Execution Flow"
        TestSetup["Test Setup<br/>Environment Creation"]
        ModelInit["Model Initialization<br/>LEARN_FUNC_DICT"]
        Training["Training Phase<br/>learn(total_timesteps)"]
        Evaluation["Evaluation Phase<br/>evaluate_policy()"]
        Validation["Validation Checks<br/>action_probability()"]
        Cleanup["Memory Cleanup<br/>del model, env"]
    end
    
    TestSetup --> ModelInit
    ModelInit --> Training
    Training --> Evaluation
    Evaluation --> Validation
    Validation --> Cleanup
    
    subgraph "Test Parameters"
        LEARN_FUNC_DICT["LEARN_FUNC_DICT<br/>Algorithm Hyperparameters"]
        RewardThreshold["reward_threshold=90<br/>Success Criteria"]
        NEvalEpisodes["n_eval_episodes=20<br/>Evaluation Rounds"]
    end
    
    LEARN_FUNC_DICT --> ModelInit
    RewardThreshold --> Evaluation
    NEvalEpisodes --> Evaluation
```

Each algorithm undergoes systematic validation through the `LEARN_FUNC_DICT` configuration, which defines algorithm-specific hyperparameters optimized for the identity learning task. The validation requires achieving a reward threshold of 90 across 20 evaluation episodes.

Sources: [tests/test_identity.py:12-71](), [tests/test_identity.py:85-88](), [tests/test_continuous.py:117-136]()

## Continuous Integration System

The project uses Travis CI with Docker-based testing to ensure consistent validation across different environments and algorithm combinations.

### CI/CD Pipeline Architecture

```mermaid
graph TB
    subgraph "Travis CI Stages"
        TestStage["Test Stage<br/>Parallel Test Execution"]
        DocStage["Documentation Stage<br/>Sphinx Build"]
        TypeStage["Type Checking Stage<br/>pytype Validation"]
        CoverageStage["Coverage Stage<br/>Codacy Integration"]
    end
    
    subgraph "Test Parallelization"
        TestAH["Unit Tests a-h<br/>TEST_GLOB=[a-h]*"]
        TestIL["Unit Tests i-l<br/>TEST_GLOB=[i-l]*"]
        TestMSA["Unit Tests m-sa<br/>TEST_GLOB={[m-r]*,sa*}"]
        TestSBZ["Unit Tests sb-z<br/>TEST_GLOB={s[b-z]*,[t-z]*}"]
        TestDet["Determinism Tests<br/>TEST_GLOB=0deterministic.py"]
    end
    
    subgraph "Docker Infrastructure"
        CPUImage["stablebaselines/stable-baselines-cpu<br/>v2.10.0"]
        GPUImage["stablebaselines/stable-baselines<br/>v2.10.0"]
        TestScript["run_tests_travis.sh<br/>Test Execution"]
    end
    
    TestStage --> TestAH
    TestStage --> TestIL
    TestStage --> TestMSA
    TestStage --> TestSBZ
    TestStage --> TestDet
    
    CPUImage --> TestScript
    TestScript --> TestAH
    TestScript --> TestIL
    TestScript --> TestMSA
    TestScript --> TestSBZ
    TestScript --> TestDet
    
    DocStage --> CPUImage
    TypeStage --> CPUImage
    CoverageStage --> CPUImage
```

The CI system splits tests into parallel jobs based on filename patterns to avoid memory issues and reduce wall-clock time. Each job runs in an isolated Docker container with pre-installed dependencies.

Sources: [.travis.yml:1-53](), [scripts/run_tests_travis.sh:19]()

### Docker Development Environment

| Component | CPU Image | GPU Image |
|-----------|-----------|-----------|
| Base Image | `ubuntu:16.04` | `nvidia/cuda:9.0-cudnn7-runtime-ubuntu16.04` |
| Tag | `stablebaselines/stable-baselines-cpu` | `stablebaselines/stable-baselines` |
| Dependencies | OpenMPI, CMake, Python 3.5+ | CUDA 9.0, cuDNN 7 + CPU deps |
| Installation | `pip install -e .[mpi,tests,docs]` | Same as CPU |
| Usage | `run_docker_cpu.sh` | `run_docker_gpu.sh` |

The Docker setup provides consistent development environments with all dependencies pre-installed. The images include development tools, testing frameworks, and documentation builders.

Sources: [Dockerfile:1-48](), [scripts/build_docker.sh:1-23](), [scripts/run_docker_cpu.sh:1-12](), [scripts/run_docker_gpu.sh:1-20]()

## Test Categories and Coverage

### Algorithm-Specific Test Suites

```mermaid
graph TD
    subgraph "Discrete Action Tests"
        DiscreteAlgos["A2C, ACER, ACKTR<br/>DQN, PPO1, PPO2, TRPO"]
        IdentityDisc["IdentityEnv(10)<br/>Discrete Action Space"]
        EvalPolicy["evaluate_policy()<br/>reward_threshold=90"]
    end
    
    subgraph "Continuous Action Tests"
        ContinuousAlgos["DDPG, TD3, SAC"]
        IdentityCont["IdentityEnvBox(eps=0.5)<br/>Continuous Action Space"]
        ActionNoise["NormalActionNoise<br/>DDPG/TD3 Exploration"]
    end
    
    subgraph "Persistence Tests"
        SaveFormats["ZIP, CloudPickle<br/>Serialization Formats"]
        StorageMethods["Path, BytesIO<br/>Storage Methods"]
        CustomObjects["CustomMlpPolicy<br/>Custom Object Loading"]
    end
    
    subgraph "Memory Tests"
        LSTMPolicies["MlpLstmPolicy<br/>CustomLSTMPolicy1-4"]
        MemoryEnv["CartPoleNoVelEnv<br/>Requires Memory"]
        LongTerm["100k timesteps<br/>reward >= 150"]
    end
    
    DiscreteAlgos --> IdentityDisc
    IdentityDisc --> EvalPolicy
    
    ContinuousAlgos --> IdentityCont
    ContinuousAlgos --> ActionNoise
    IdentityCont --> EvalPolicy
    
    SaveFormats --> StorageMethods
    StorageMethods --> CustomObjects
    
    LSTMPolicies --> MemoryEnv
    MemoryEnv --> LongTerm
```

Each test category targets specific algorithm capabilities:
- **Identity tests** verify basic learning on simple tasks
- **Continuous tests** validate action space handling and exploration
- **Save/load tests** ensure model persistence across formats
- **LSTM tests** confirm memory-dependent learning

Sources: [tests/test_identity.py:74-89](), [tests/test_continuous.py:109-136](), [tests/test_save.py:38-136](), [tests/test_lstm_policy.py:102-133]()

## Development Workflow

### Build and Test Commands

The project provides standardized commands through `Makefile` for common development tasks:

| Command | Script | Purpose |
|---------|--------|---------|
| `make pytest` | `./scripts/run_tests.sh` | Run test suite with coverage |
| `make type` | `pytype -j auto` | Type checking validation |
| `make doc` | `cd docs && make html` | Build documentation |
| `make docker-cpu` | `./scripts/build_docker.sh` | Build CPU Docker image |
| `make docker-gpu` | `USE_GPU=True ./scripts/build_docker.sh` | Build GPU Docker image |

### Test Execution Patterns

The testing system uses pytest markers to categorize and control test execution:

- `@pytest.mark.slow` - Long-running algorithm training tests
- `@pytest.mark.expensive` - Resource-intensive validation tests
- `@pytest.mark.parametrize` - Parameterized tests across algorithms/policies

Tests automatically handle resource cleanup through try/finally blocks and explicit memory management with `del model, env` statements to prevent memory leaks during continuous integration.

Sources: [Makefile:1-42](), [tests/test_identity.py:74](), [tests/test_lstm_policy.py:101](), [tests/test_continuous.py:34]()

---

