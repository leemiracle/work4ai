<!-- source: DeepWiki mcp.deepwiki.com · repo PaddlePaddle/PARL · page 8 Development and Testing · fetched 2026-11-13 -->

# Development and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/unittest.yml](.github/workflows/unittest.yml)
- [.teamcity/CHANGELOG.md](.teamcity/CHANGELOG.md)
- [.teamcity/Dockerfile](.teamcity/Dockerfile)
- [.teamcity/action_build.sh](.teamcity/action_build.sh)
- [.teamcity/build.sh](.teamcity/build.sh)
- [.teamcity/requirements.txt](.teamcity/requirements.txt)
- [CMakeLists.txt](CMakeLists.txt)
- [parl/remote/remote_class_serialization.py](parl/remote/remote_class_serialization.py)
- [parl/remote/test_utils.py](parl/remote/test_utils.py)
- [parl/remote/tests/cluster_monitor_2_test.py](parl/remote/tests/cluster_monitor_2_test.py)
- [parl/remote/tests/cluster_monitor_3_test.py](parl/remote/tests/cluster_monitor_3_test.py)
- [parl/remote/tests/cluster_monitor_test.py](parl/remote/tests/cluster_monitor_test.py)
- [parl/remote/tests/cluster_notebook_2_test.py](parl/remote/tests/cluster_notebook_2_test.py)
- [parl/remote/tests/cluster_notebook_test.py](parl/remote/tests/cluster_notebook_test.py)
- [parl/remote/tests/cluster_test.py](parl/remote/tests/cluster_test.py)
- [parl/remote/tests/get_set_attribute_notebook_test.py](parl/remote/tests/get_set_attribute_notebook_test.py)
- [parl/remote/tests/log_server_test.py](parl/remote/tests/log_server_test.py)
- [parl/remote/tests/mocking_env_test.py](parl/remote/tests/mocking_env_test.py)
- [parl/remote/tests/reset_job_test.py](parl/remote/tests/reset_job_test.py)
- [parl/remote/tests/reset_job_test_alone.py](parl/remote/tests/reset_job_test_alone.py)
- [parl/utils/test_utils.py](parl/utils/test_utils.py)
- [setup.py](setup.py)

</details>



This page provides an overview of PARL's development infrastructure, including the testing framework, CI/CD pipeline, and coding standards. Detailed information about specific topics can be found in the sub-pages:

- **Page 8.1: Testing Framework** - Comprehensive guide to the test infrastructure
- **Page 8.2: CI/CD Pipeline** - Detailed CI/CD configuration and workflows

## Development Environment Setup

PARL requires specific dependencies and tools for development and testing.

### Core Dependencies

The package dependencies are defined in [setup.py:72-89]() and include:

| Dependency Category | Packages | Purpose |
|-------------------|----------|---------|
| Deep Learning | PaddlePaddle or PyTorch | Backend framework |
| Distributed | pyzmq, grpcio, protobuf | Remote execution system |
| Logging | termcolor, tensorboardX, tensorboard | Visualization and logging |
| Web | flask, flask_cors | Cluster monitoring dashboard |
| System | psutil, pynvml | Resource monitoring |
| Serialization | cloudpickle, scipy | Data serialization |

### Development Installation

For development with immediate code reflection:

```bash
git clone https://github.com/PaddlePaddle/PARL.git
cd PARL
pip install -e .
```

The `-e` flag creates an editable installation where code changes take effect without reinstalling.

Sources: [setup.py:62-89]()

## Build and Package System

### Build System Architecture

PARL uses setuptools with custom package discovery implemented in [setup.py:28-40](). The build process integrates version management, dependency resolution, and CLI tool registration.

**Build System Components**

```mermaid
graph TB
    setup["setup.py"] --> findPkg["_find_packages()<br/>Lines 28-40"]
    setup --> findVer["find_version()<br/>Lines 49-59"]
    setup --> instReq["install_requires<br/>Lines 72-89"]
    setup --> entryPts["entry_points<br/>Line 100"]
    
    findPkg --> pkgList["Package List<br/>parl.*, parl.core.*, etc"]
    findVer --> version["__version__ from<br/>parl/__init__.py"]
    instReq --> deps["Dependencies:<br/>pyzmq, grpcio, flask, etc"]
    entryPts --> xparlCLI["xparl CLI<br/>parl.remote.scripts:main"]
    
    pkgList --> setupFunc["setuptools.setup()"]
    version --> setupFunc
    deps --> setupFunc
    xparlCLI --> setupFunc
    
    setupFunc --> wheel["Distribution Package<br/>.whl or .tar.gz"]
```

### Key Build Functions

- **`_find_packages()`** [setup.py:28-40](): Recursively discovers all Python packages by locating `__init__.py` files, supporting both Windows and Unix path formats
- **`find_version()`** [setup.py:49-59](): Extracts version string from `parl/__init__.py` using regex pattern matching
- **Entry Point Registration** [setup.py:100](): Registers `xparl` as a console script pointing to `parl.remote.scripts:main`

Sources: [setup.py:28-101]()

## Testing Infrastructure Overview

PARL uses a CMake-based testing system with CTest as the test runner. Tests are organized by category and can be executed in different configurations. See **Page 8.1: Testing Framework** for comprehensive details.

### Test Organization

**CMake Test Configuration System**

```mermaid
graph TB
    CMakeLists["CMakeLists.txt"] --> TestOpts["Test Options<br/>Lines 20-27"]
    TestOpts --> WithTesting["WITH_TESTING"]
    TestOpts --> IsTorchTest["IS_TESTING_TORCH"]
    TestOpts --> IsRemoteTest["IS_TESTING_REMOTE"]
    TestOpts --> IsSerialTest["IS_TESTING_SERIALLY"]
    TestOpts --> IsGPUTest["IS_TESTING_REMOTE_WITH_GPU"]
    
    TestOpts --> pyTestFunc["py_test()<br/>Lines 31-50"]
    pyTestFunc --> testDiscovery["GLOB_RECURSE *_test.py<br/>Lines 111-122"]
    testDiscovery --> ctestExec["ctest Execution"]
    
    buildSh[".teamcity/build.sh"] --> runTestCPU["run_test_with_cpu()<br/>Lines 146-169"]
    buildSh --> runTestGPU["run_test_with_gpu()<br/>Lines 124-144"]
    buildSh --> runExamples["run_example_test()<br/>Lines 32-90"]
    
    runTestCPU --> ctestExec
    runTestGPU --> ctestExec
```

### Test Categories and Patterns

| Category | File Pattern | CMake Flag | Description |
|----------|--------------|------------|-------------|
| Unit Tests | `*_test.py` | Default | Core functionality tests |
| Torch Tests | `*_test_torch.py` | `IS_TESTING_TORCH` | PyTorch backend tests |
| Paddle Tests | `*_test_paddle.py` | Default | PaddlePaddle backend tests |
| Remote Tests | `*remote*_test.py` | `IS_TESTING_REMOTE` | Distributed system tests |
| Serial Tests | `*_test_alone.py` | `IS_TESTING_SERIALLY` | Non-parallel tests |
| GPU Tests | `*remote*gpu*_test.py` | `IS_TESTING_REMOTE_WITH_GPU` | GPU-specific tests |

### Test Utility Classes

PARL provides specialized test utilities in [parl/utils/test_utils.py]():

- **`XparlTestCase`** [parl/utils/test_utils.py:30-86](): Base class for remote/distributed tests
  - `add_master()`: Starts a Master node on a free port
  - `add_worker(n_cpu)`: Spawns Worker processes via `xparl connect`
  - `remove_all_workers()`: Cleanly terminates all workers
  - Automatic cleanup in `tearDown()`

Example test structure from [parl/remote/tests/cluster_test.py:55-76]():

```python
class TestCluster(XparlTestCase):
    def test_actor_exception(self):
        self.add_master()
        self.add_worker(n_cpu=1)
        parl.connect('localhost:{}'.format(self.port))
        
        actor = Actor()  # @parl.remote_class decorated
        # Test logic here
```

### Running Tests Locally

```bash
# Basic test execution
mkdir build && cd build
cmake ..
ctest --output-on-failure -j20

# Category-specific tests
cmake .. -DIS_TESTING_TORCH=ON        # PyTorch tests only
cmake .. -DIS_TESTING_REMOTE=ON       # Remote module tests
cmake .. -DIS_TESTING_SERIALLY=ON     # Serial tests

# Via build script
bash .teamcity/build.sh test          # All tests
bash .teamcity/build.sh test py38     # Python 3.8 environment
```

Sources: [CMakeLists.txt:15-124](), [parl/utils/test_utils.py:30-86](), [parl/remote/tests/cluster_test.py:55-76](), [.teamcity/build.sh:124-169]()

## CI/CD Pipeline Overview

PARL uses dual CI systems for comprehensive testing: GitHub Actions for PR validation and TeamCity for extended testing. See **Page 8.2: CI/CD Pipeline** for detailed configuration.

### Multi-Platform CI Architecture

**CI System Integration**

```mermaid
graph TB
    PR["Pull Request to develop"] --> GHA["GitHub Actions<br/>.github/workflows/unittest.yml"]
    PR --> TC["TeamCity<br/>.teamcity/build.sh"]
    
    GHA --> CheckStyleJob["CheckStyle Job<br/>Lines 9-26"]
    GHA --> PaddleJob["PaddleTest Job<br/>Lines 28-55"]
    GHA --> TorchJob["TorchTest Job<br/>Lines 57-84"]
    GHA --> ExampleJob["ExampleTest Job<br/>Lines 86-113"]
    
    CheckStyleJob --> checkStyleFunc["check_style()<br/>.teamcity/action_build.sh:116-130"]
    PaddleJob --> testPaddle["test_paddle command<br/>Lines 175-195"]
    TorchJob --> testTorch["test_torch command<br/>Lines 197-224"]
    ExampleJob --> exampleFunc["example command<br/>Lines 34-96"]
    
    TC --> buildShMain["main() function<br/>Lines 243-282"]
    buildShMain --> testCmd["test command"]
    buildShMain --> checkCmd["check_style command"]
    buildShMain --> exampleCmd["example command"]
    
    testCmd --> runAllTest["run_all_test_with_pyenv()<br/>Lines 189-240"]
    runAllTest --> py36["Python 3.6 env"]
    runAllTest --> py37["Python 3.7 env"]
    runAllTest --> py38["Python 3.8 env"]
    runAllTest --> py39["Python 3.9 env"]
```

### GitHub Actions Workflows

GitHub Actions configuration in [.github/workflows/unittest.yml:1-114]() defines four parallel jobs:

1. **CheckStyle** [Lines 9-26](): Validates code formatting with pre-commit
2. **PaddleTest** [Lines 28-55](): Runs unit tests with PaddlePaddle (Python 3.8, 3.9)
3. **TorchTest** [Lines 57-84](): Runs unit tests with PyTorch (Python 3.8)
4. **ExampleTest** [Lines 86-113](): Validates all example implementations (Python 3.8)

### TeamCity Testing Matrix

TeamCity orchestrated by [.teamcity/build.sh:189-240]() tests multiple configurations:

| Python Version | PaddlePaddle Tests | PyTorch Tests | GPU Tests | Remote Tests |
|----------------|-------------------|---------------|-----------|--------------|
| 3.6 | ✓ | - | - | ✓ |
| 3.7 | ✓ | ✓ | - | ✓ |
| 3.8 | ✓ | - | ✓ | ✓ |
| 3.9 | ✓ | - | - | ✓ |

Key functions in the TeamCity build system:

- **`run_all_test_with_pyenv()`** [.teamcity/build.sh:189-240](): Main test orchestrator for each Python environment
- **`run_test_with_cpu()`** [.teamcity/build.sh:146-169](): Executes CPU-only tests via CTest
- **`run_test_with_gpu()`** [.teamcity/build.sh:124-144](): Executes GPU tests with GPU resources
- **`run_example_test()`** [.teamcity/build.sh:32-90](): Validates all example code

Sources: [.github/workflows/unittest.yml:1-114](), [.teamcity/build.sh:124-240](), [.teamcity/Dockerfile:16-24]()

## Code Style and Standards

PARL enforces consistent code style through automated checks integrated into the CI pipeline.

### Style Checking System

**Pre-commit Hook Integration**

```mermaid
graph TB
    preCommit["pre-commit Framework"] --> preCommitCfg[".pre-commit-config.yaml"]
    
    checkStyleFunc["check_style()<br/>.teamcity/action_build.sh:116-130"] --> installHooks["pre-commit install"]
    installHooks --> runChecks["pre-commit run -a"]
    
    runChecks --> pyStyle["Python Style Checks<br/>PEP 8 compliance"]
    runChecks --> cppStyle["C++ Style Checks<br/>clang-format"]
    
    pyStyle --> abort["abort() on failure<br/>Lines 110-114"]
    cppStyle --> abort
    
    abort --> gitDiff["Display git diff"]
    abort --> exitOne["exit 1"]
```

### Setting Up Style Checks

Install and configure pre-commit hooks:

```bash
# Install pre-commit tool
pip install pre-commit

# Install git hooks
pre-commit install

# Run all checks manually
pre-commit run -a
```

The `check_style()` function in [.teamcity/action_build.sh:116-130]() enforces style compliance:
- Installs pre-commit hooks
- Runs all configured checks
- Displays diffs for violations
- Exits with error code 1 on failure via `abort()` [Lines 110-114]()

### Style Check Execution Flow

1. **Local Development**: Pre-commit hooks run automatically on `git commit`
2. **CI Validation**: GitHub Actions CheckStyle job [.github/workflows/unittest.yml:21-26]() runs `check_style` command
3. **Failure Handling**: Style violations block merge until resolved

Sources: [.teamcity/action_build.sh:110-130](), [.github/workflows/unittest.yml:9-26]()

## Development Workflow

### Standard Contribution Process

**Development and Review Workflow**

```mermaid
graph TB
    fork["Fork Repository<br/>github.com/PaddlePaddle/PARL"] --> clone["Clone Locally<br/>git clone"]
    clone --> branch["Create Feature Branch<br/>git checkout -b feature-name"]
    branch --> develop["Implement Changes"]
    
    develop --> addTests["Write Unit Tests<br/>*_test.py files"]
    addTests --> localTest["Run Tests Locally<br/>ctest or build.sh"]
    localTest --> styleCheck["Run Style Checks<br/>pre-commit run -a"]
    
    styleCheck --> commit["Commit Changes<br/>git commit"]
    commit --> push["Push to Fork<br/>git push origin feature-name"]
    push --> pr["Create Pull Request<br/>Target: develop branch"]
    
    pr --> ciRun["CI Validation Runs"]
    ciRun --> ghActions["GitHub Actions<br/>4 parallel jobs"]
    ciRun --> teamcity["TeamCity<br/>Full test matrix"]
    
    ghActions --> ciPass{CI Pass?}
    teamcity --> ciPass
    
    ciPass -->|No| fixIssues["Fix Issues"]
    fixIssues --> commit
    
    ciPass -->|Yes| review["Code Review"]
    review --> changes{Changes<br/>Requested?}
    changes -->|Yes| fixIssues
    changes -->|No| merge["Merge to develop"]
```

### Test Development Guidelines

When adding new features, follow these testing practices:

1. **Test Location**: Place tests in appropriate test directories
   - Core tests: `parl/tests/`
   - Remote tests: `parl/remote/tests/`
   - Algorithm tests: alongside algorithm implementation

2. **Test Naming Convention**:
   - Unit tests: `*_test.py`
   - PyTorch tests: `*_test_torch.py`
   - PaddlePaddle tests: `*_test_paddle.py`
   - Serial tests: `*_test_alone.py`

3. **Use Test Utilities**: Inherit from `XparlTestCase` [parl/utils/test_utils.py:30]() for distributed tests

4. **Example Test Structure**:
```python
from parl.utils.test_utils import XparlTestCase
import parl

@parl.remote_class
class TestActor(object):
    def method(self):
        return "value"

class TestFeature(XparlTestCase):
    def test_basic_functionality(self):
        self.add_master()
        self.add_worker(n_cpu=1)
        parl.connect('localhost:{}'.format(self.port))
        
        actor = TestActor()
        result = actor.method()
        self.assertEqual(result, "value")
```

Sources: [.github/workflows/unittest.yml:1-114](), [parl/utils/test_utils.py:30-86](), [parl/remote/tests/cluster_test.py:25-66]()

## Example Development and Testing

PARL maintains comprehensive examples that are validated in CI. When contributing new examples, follow the established structure.

### Example Repository Structure

Standard example organization:

```
examples/AlgorithmName/
├── train.py               # Main training script
├── model.py              # Neural network model definition  
├── agent.py              # Agent implementation (optional)
├── requirements.txt      # Algorithm-specific dependencies
└── README.md             # Usage documentation
```

### Example Testing in CI

The `run_example_test()` function [.teamcity/build.sh:32-90]() validates examples:

**Example Test Execution Flow**

```mermaid
graph TB
    runExTest["run_example_test()<br/>Line 32"] --> modifyReqs["Remove PARL from requirements<br/>Lines 35-37"]
    
    modifyReqs --> quickstart["QuickStart Example<br/>Lines 39-41"]
    modifyReqs --> dqn["DQN Example<br/>Lines 43-45"]
    modifyReqs --> ppo["PPO Examples<br/>Lines 51-57"]
    modifyReqs --> sac["SAC Example<br/>Lines 59-61"]
    modifyReqs --> td3["TD3 Example<br/>Lines 63-65"]
    modifyReqs --> ddpg["DDPG Example<br/>Lines 71-73"]
    
    modifyReqs --> distES["ES with xparl cluster<br/>Lines 75-79"]
    modifyReqs --> distA2C["A2C with xparl cluster<br/>Lines 81-85"]
    modifyReqs --> maddpg["MADDPG Multi-Agent<br/>Lines 87-89"]
    
    distES --> xparlStart["xparl start --port 8837<br/>--cpu_num 24"]
    distA2C --> xparlStart2["xparl start --port 8110<br/>--cpu_num 5"]
    
    xparlStart --> trainScript["Run training script"]
    xparlStart2 --> trainScript
    quickstart --> trainScript
    dqn --> trainScript
    ppo --> trainScript
    sac --> trainScript
    td3 --> trainScript
    ddpg --> trainScript
    maddpg --> trainScript
    
    trainScript --> xparlStop["xparl stop"]
```

### Tested Example Algorithms

| Algorithm | Type | Cluster Required | Test Line |
|-----------|------|------------------|-----------|
| QuickStart | Simple RL | No | [39-41]() |
| DQN | Value-based | No | [43-45]() |
| DQN_variant | Value-based | No | [47-49]() |
| PPO | Policy-gradient | No | [51-57]() |
| SAC | Actor-critic | No | [59-61]() |
| TD3 | Actor-critic | No | [63-65]() |
| OAC | Actor-critic | No | [67-69]() |
| DDPG | Actor-critic | No | [71-73]() |
| ES | Evolution strategy | Yes (24 CPUs) | [75-79]() |
| A2C | Actor-critic | Yes (5 CPUs) | [81-85]() |
| MADDPG | Multi-agent | No | [87-89]() |

### Example Validation Process

Before each example test:
1. Remove `paddlepaddle` and `parl` from requirements [Lines 35-37]()
2. Install example-specific dependencies
3. Execute training script with limited steps/episodes
4. Uninstall dependencies to avoid conflicts

Distributed examples additionally:
- Start xparl cluster with specified CPU count
- Execute distributed training
- Stop cluster after completion

Sources: [.teamcity/build.sh:32-90](), [.teamcity/action_build.sh:34-96]()

## Test Infrastructure Details

### CMake Test Configuration

The [CMakeLists.txt:15-124]() file defines the test infrastructure with build options controlling test categories:

| CMake Option | Default | Purpose |
|--------------|---------|---------|
| `WITH_TESTING` | ON | Enable test build system |
| `IS_TESTING_SERIALLY` | OFF | Run non-parallel tests |
| `IS_TESTING_IMPORT` | OFF | Test package import |
| `IS_TESTING_TORCH` | OFF | Run PyTorch-specific tests |
| `IS_TESTING_FLUID` | OFF | Run Fluid backend tests |
| `IS_TESTING_REMOTE` | OFF | Run remote module tests |
| `IS_TESTING_REMOTE_WITH_GPU` | OFF | Run GPU remote tests |

### Test Discovery and Execution

The `py_test()` function [CMakeLists.txt:31-50]() wraps Python test files for CTest:

```cmake
function(py_test TARGET_NAME)
    # Extract file name and working directory
    get_filename_component(WORKING_DIR ${py_test_SRCS} DIRECTORY)
    get_filename_component(FILE_NAME ${py_test_SRCS} NAME)
    
    # Add CTest target
    add_test(NAME ${TARGET_NAME}
        COMMAND python -u ${FILE_NAME} ${py_test_ARGS}
        WORKING_DIRECTORY ${COMBINED_PATH})
    
    # Set 500 second timeout
    set_tests_properties(${TARGET_NAME} PROPERTIES TIMEOUT 500)
endfunction()
```

Test discovery patterns [Lines 77-122]():
- Default: `*_test.py` (excluding remote)
- Serial: `*_test_alone.py`
- Torch: `*_test_torch.py`
- Remote: `*remote*_test.py` (excluding GPU)
- GPU Remote: `*remote*gpu*_test.py`

Sources: [CMakeLists.txt:15-124]()

## Troubleshooting Common Development Issues

### Python Environment Issues

If you encounter issues with Python environments during testing:

1. Use separate virtual environments for different Python versions
2. Make sure to install the correct version of PaddlePaddle/PyTorch for your environment
3. Run tests with specific Python versions using the TeamCity build script:
   ```bash
   bash .teamcity/build.sh test py38  # Test with Python 3.8
   ```

### CUDA/GPU Testing Issues

For GPU-related testing issues:

1. Ensure CUDA is properly installed and visible
2. Verify that the appropriate GPU drivers are installed
3. Run GPU-specific tests:
   ```bash
   # In build directory
   cmake .. -DIS_TESTING_REMOTE_WITH_GPU=ON
   ctest --output-on-failure
   ```

Sources: [.teamcity/build.sh:124-244]()

---

