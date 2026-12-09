<!-- source: DeepWiki mcp.deepwiki.com · repo modelscope/modelscope · page 11 Development and Testing · fetched 2026-11-28 -->

# Development and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dev_scripts/ci_container_test.sh](.dev_scripts/ci_container_test.sh)
- [.dev_scripts/dockerci.sh](.dev_scripts/dockerci.sh)
- [.github/workflows/citest.yaml](.github/workflows/citest.yaml)
- [.github/workflows/lint.yaml](.github/workflows/lint.yaml)
- [MANIFEST.in](MANIFEST.in)
- [modelscope/pipelines/cv/ocr_utils/ops.py](modelscope/pipelines/cv/ocr_utils/ops.py)
- [modelscope/utils/device.py](modelscope/utils/device.py)
- [modelscope/utils/model_tag.py](modelscope/utils/model_tag.py)
- [modelscope/utils/test_utils.py](modelscope/utils/test_utils.py)
- [setup.cfg](setup.cfg)
- [tests/run.py](tests/run.py)
- [tests/run_analysis.py](tests/run_analysis.py)
- [tests/utils/case_file_analyzer.py](tests/utils/case_file_analyzer.py)
- [tests/utils/source_file_analyzer.py](tests/utils/source_file_analyzer.py)
- [tests/utils/test_device.py](tests/utils/test_device.py)

</details>



This document provides a comprehensive guide to the development and testing infrastructure of ModelScope. It covers the testing framework, continuous integration, regression testing tools, and best practices for developers who want to contribute to the project. For detailed guidelines on how to contribute, see [Contributing Guide](#10.2).

## Testing Framework Architecture

The ModelScope testing system is built upon Python's unittest framework with sophisticated enhancements for intelligent test discovery, parallel execution, Docker-based CI, and regression testing to ensure model behavior consistency across changes.

### Core Testing Infrastructure

```mermaid
graph TB
    subgraph "Test Discovery & Analysis"
        RunAnalysis["run_analysis.py<br/>Smart Test Selection"]
        CaseAnalyzer["case_file_analyzer.py<br/>AST-based Test Parsing"]
        SourceAnalyzer["source_file_analyzer.py<br/>Code Dependency Analysis"]
    end
    
    subgraph "Test Execution Engine"
        TestRunner["run.py<br/>TimeCostTextTestRunner"]
        TestUtils["test_utils.py<br/>DistributedTestCase"]
        ModelTag["model_tag.py<br/>Result Tracking"]
    end
    
    subgraph "CI/CD Pipeline"
        GitHubActions[".github/workflows/citest.yaml<br/>GitHub Actions"]
        DockerCI["dockerci.sh<br/>Docker Orchestration"]
        ContainerTest["ci_container_test.sh<br/>Container Execution"]
    end
    
    subgraph "Test Organization"
        TestLevels["TEST_LEVEL<br/>(0=P0, 1=P1, 2=P2)"]
        ParallelExec["Parallel Workers<br/>(GPU allocation)"]
        ResultCollection["pandas DataFrame<br/>Result Aggregation"]
    end
    
    Developer -->|"git changes"| RunAnalysis
    RunAnalysis -->|"uses"| CaseAnalyzer
    RunAnalysis -->|"uses"| SourceAnalyzer
    RunAnalysis -->|"selects tests"| TestRunner
    
    GitHubActions -->|"triggers"| DockerCI
    DockerCI -->|"executes"| ContainerTest
    ContainerTest -->|"runs"| TestRunner
    
    TestRunner -->|"creates"| TestUtils
    TestRunner -->|"reports to"| ModelTag
    TestRunner -->|"manages"| ParallelExec
    TestRunner -->|"generates"| ResultCollection
    
    TestLevels -->|"filters"| TestRunner
```

Sources: [tests/run.py:1-645](), [tests/run_analysis.py:1-400](), [tests/utils/case_file_analyzer.py:1-500](), [tests/utils/source_file_analyzer.py:1-411](), [modelscope/utils/test_utils.py:1-390](), [.github/workflows/citest.yaml:1-76](), [.dev_scripts/dockerci.sh:1-86](), [.dev_scripts/ci_container_test.sh:1-50]()

## Smart Test Selection and Execution Flow

The test execution system implements intelligent test selection based on git changes and sophisticated parallel execution with Docker containerization.

### Test Discovery and Selection

```mermaid
flowchart TD
    Start["python tests/run.py"] --> CheckDiff{"--no-diff flag?"}
    
    CheckDiff -->|"False"| GetChanges["get_modified_files()<br/>PR_CHANGED_FILES or git diff"]
    CheckDiff -->|"True"| AllTests["gather_test_suites_files()<br/>All test_*.py files"]
    
    GetChanges --> AnalyzeDiff["analysis_diff()<br/>Modified register modules"]
    AnalyzeDiff --> MapTests["get_test_suites_to_run()<br/>Map modules to test cases"]
    
    subgraph "Smart Mapping Process"
        MapTests --> PipelineMap["task_pipeline_test_suite_map<br/>Tasks to test files"]
        MapTests --> TrainerMap["trainer_test_suite_map<br/>Trainers to test files"]
        MapTests --> ModelMap["model_trainer_map<br/>Models to tests"]
    end
    
    PipelineMap --> SelectedTests["Selected test cases"]
    TrainerMap --> SelectedTests
    ModelMap --> SelectedTests
    AllTests --> SelectedTests
    
    SelectedTests --> ExecutionMode{"Execution Mode?"}
    
    ExecutionMode -->|"--subprocess"| SubprocessMode["run_in_subprocess()<br/>Isolated execution"]
    ExecutionMode -->|"--parallel N"| ParallelMode["parallel_run_case()<br/>N worker processes"]
    ExecutionMode -->|"default"| StandardMode["main()<br/>Sequential execution"]
```

### Parallel Test Execution

```mermaid
flowchart LR
    ParallelStart["parallel_run_case()"] --> WorkerPool["worker_processes = [None] * parallel"]
    
    WorkerPool --> WaitWorker["wait_for_free_worker()<br/>Find available GPU"]
    WaitWorker --> StartWorker["async_run_command_with_popen()<br/>CUDA_VISIBLE_DEVICES=device_id"]
    
    StartWorker --> TestExec["python tests/run.py --pattern test_file.py"]
    TestExec --> CollectResult["collect_test_results()<br/>TimeCostTextTestResult"]
    
    CollectResult --> SaveResult["save_test_result()<br/>pandas DataFrame"]
    SaveResult --> WaitAll["wait_for_workers()<br/>All processes complete"]
    
    WaitAll --> FinalReport["statistics_test_result()<br/>Success/Failure summary"]
```

Sources: [tests/run_analysis.py:208-307](), [tests/run.py:267-285](), [tests/run.py:409-474](), [tests/run.py:152-177](), [tests/run.py:220-265]()

## Three-Tier Testing System

ModelScope implements a sophisticated three-tier testing approach controlled by the `TEST_LEVEL` environment variable and the `set_test_level()` function in `test_utils.py`.

### Test Level Configuration

| Level | Name | Purpose | Usage Context | Control Function |
|-------|------|---------|---------------|------------------|
| 0     | P0   | Critical tests that must pass | CI pipeline, quick verification | `test_level() >= 0` |
| 1     | P1   | Important tests for most changes | Pre-submit testing | `test_level() >= 1` |
| 2     | P2   | Comprehensive tests | Nightly builds, release validation | `test_level() >= 2` |

### Test Level Implementation

The test level system is implemented through several key components:

```python
# In modelscope/utils/test_utils.py
TEST_LEVEL = 2  # Default comprehensive testing
TEST_LEVEL_STR = 'TEST_LEVEL'

def test_level():
    global TEST_LEVEL
    if TEST_LEVEL_STR in os.environ:
        TEST_LEVEL = int(os.environ[TEST_LEVEL_STR])
    return TEST_LEVEL

def set_test_level(level: int):
    global TEST_LEVEL
    TEST_LEVEL = level
```

### Test Level Usage in Test Cases

Tests use the `@unittest.skipUnless` decorator to control execution based on test level:

```python
@unittest.skipUnless(test_level() >= 0, 'skip test in current test level')
def test_basic_functionality():
    # P0: Critical functionality - runs at all levels
    
@unittest.skipUnless(test_level() >= 1, 'skip test in current test level') 
def test_important_functionality():
    # P1: Important functionality - runs at level 1 and 2
    
@unittest.skipUnless(test_level() >= 2, 'skip test in current test level')
def test_comprehensive_functionality():
    # P2: Comprehensive testing - runs only at level 2
```

### CI Integration

The test runner automatically sets the test level based on command-line arguments:

```bash
# Set test level in CI or manual execution
python tests/run.py --level 0  # P0 only
python tests/run.py --level 1  # P0 + P1
python tests/run.py --level 2  # P0 + P1 + P2 (default)
```

Sources: [modelscope/utils/test_utils.py:24-63](), [tests/run.py:601-636](), [tests/pipelines/test_fill_mask.py:50-66](), [tests/pipelines/test_word_segmentation.py:97-105]()

## Running Tests

The main test runner (`tests/run.py`) supports several options:

- `--list_tests`: List all tests without running them
- `--pattern`: Specify a pattern for test file discovery (default: `test_*.py`)
- `--test_dir`: Specify the directory to search for tests (default: `tests`)
- `--level`: Set the test level (0, 1, or 2)
- `--parallel`: Run tests in parallel with the specified number of processes
- `--no-diff`: Run all tests instead of only those affected by changes
- `--suites`: Run specific test suites

Example usage:

```bash
# Run all P0 tests
python tests/run.py --level 0

# Run a specific test file
python tests/run.py --pattern test_fill_mask.py

# Run tests in parallel with 4 processes
python tests/run.py --parallel 4

# Run only tests affected by recent git changes
python tests/run.py
```

Sources: [tests/run.py:593-632](), [.dev_scripts/ci_container_test.sh:43-49]()

## Test Structure

A typical test file in ModelScope follows this structure:

```python
import unittest
from modelscope.utils.test_utils import test_level

class MyFeatureTest(unittest.TestCase):
    def setUp(self):
        # Setup code runs before each test
        self.model_id = 'damo/some_model_id'
        
    @unittest.skipUnless(test_level() >= 0, 'skip test in current test level')
    def test_basic_functionality(self):
        # Test P0 (critical) functionality
        
    @unittest.skipUnless(test_level() >= 1, 'skip test in current test level')
    def test_advanced_functionality(self):
        # Test P1 (important) functionality
```

The test framework collects these test classes, builds them into test suites, and executes them based on the current test level setting.

Sources: [tests/pipelines/test_fill_mask.py:17-29](), [tests/pipelines/test_nli.py:14-26]()

## Pipeline Tests

Many tests in ModelScope validate the functionality of pipelines, which are the primary interface for using models. Here's an example pattern:

```python
def test_run_with_model_name(self):
    # Create a pipeline using a model from the hub
    pipeline_ins = pipeline(task=Tasks.fill_mask, model=self.model_id)
    
    # Monitor model forward pass with regression tool (optional)
    with self.regress_tool.monitor_module_single_forward(
            pipeline_ins.model, 'model_name'):
        
        # Execute the pipeline with test input
        result = pipeline_ins(input=self.test_input)
    
    # Verify the results
    self.assertIn('text', result)
```

Sources: [tests/pipelines/test_fill_mask.py:131-140](), [tests/pipelines/test_nli.py:50-56](), [tests/pipelines/test_zero_shot_classification.py:64-74]()

## Regression Testing

ModelScope includes a powerful regression testing framework in `modelscope.utils.regress_test_utils` that ensures model outputs remain consistent between code versions. This is crucial for machine learning models where subtle changes can affect behavior.

```mermaid
flowchart TD
    Start["Start Regression Test"] --> Mode{"Mode?"}
    
    Mode -->|"baseline=True"| Baseline["Create Baseline Records<br>(First Run)"]
    Mode -->|"baseline=False"| Comparison["Compare Against Baseline<br>(Subsequent Runs)"]
    
    subgraph "Monitoring Options"
        Comparison --> MonitorType{"What to Monitor?"}
        MonitorType -->|"monitor_module_single_forward()"| Forward["Monitor Single Forward Pass"]
        MonitorType -->|"monitor_module_train()"| Training["Monitor Training Process"]
        
        Forward --> CompareOutputs["Compare Model Outputs"]
        Training --> CompareItems["Compare Multiple Items:"]
        CompareItems --> Config["Configuration"]
        CompareItems --> Weights["Model Weights"]
        CompareItems --> Optimizer["Optimizer State"]
        CompareItems --> LRScheduler["LR Scheduler State"]
        CompareItems --> Random["Random Seeds"]
    end
    
    CompareOutputs --> Result["Test Result: Pass/Fail"]
    Config --> Result
    Weights --> Result
    Optimizer --> Result
    LRScheduler --> Result
    Random --> Result
```

Sources: [modelscope/utils/regress_test_utils.py:26-169](), [modelscope/utils/regress_test_utils.py:340-454](), [tests/pipelines/test_fill_mask.py:48]()

## Advanced Testing Utilities

### Distributed Testing Support

ModelScope provides comprehensive distributed testing capabilities through the `DistributedTestCase` class for testing multi-GPU scenarios:

```python
from modelscope.utils.test_utils import DistributedTestCase

class DistTest(DistributedTestCase):
    def test_distributed_training(self):
        def _test_distributed_func(*args, **kwargs):
            # Distributed test logic here
            init_dist(launcher='pytorch')
            # ... test implementation
            return result
        
        # Run test across 2 GPUs
        self.start(
            _test_distributed_func,
            num_gpus=2,
            assert_callback=lambda x: self.assertEqual(x, expected_value),
            *test_args,
            **test_kwargs
        )
```

The `DistributedTestCase` automatically:
- Creates temporary Python scripts for distributed execution
- Manages GPU allocation and process synchronization  
- Handles distributed communication setup
- Collects and validates results from multiple processes

### Regression Testing with MsRegressTool

The `MsRegressTool` class provides sophisticated regression testing capabilities:

```python
from modelscope.utils.regress_test_utils import MsRegressTool, IgnoreKeyFn

# Create regression tool (baseline=False to compare against baseline)
regress_tool = MsRegressTool(baseline=False)

# Monitor a model's forward pass
with regress_tool.monitor_module_single_forward(
        model,
        'model_name',
        compare_fn=IgnoreKeyFn('.*intermediate_act_fn')):
    result = model(**inputs)

# Monitor training process including optimizer state
with regress_tool.monitor_module_train(
        model, 
        'training_session',
        optimizer=optimizer,
        lr_scheduler=lr_scheduler):
    # Training logic
    loss = model(inputs)
    loss.backward()
    optimizer.step()
```

### Model Result Tracking

The `ModelTag` system provides automated tracking of model test results:

```python
# Automatic result reporting in tests/run.py
model_cases = get_case_model_info()
for model_name, case_info in model_cases.items():
    if result == ModelTag.MODEL_PASS:
        commit_model_ut_result(model_name, ModelTag.MODEL_PASS)
    elif any_failures:
        commit_model_ut_result(model_name, ModelTag.MODEL_FAIL)
```

The system tracks:
- `MODEL_SKIP = 0`: Test was skipped
- `MODEL_FAIL = 1`: Test failed  
- `MODEL_PASS = 2`: Test passed

Sources: [modelscope/utils/test_utils.py:256-390](), [modelscope/utils/regress_test_utils.py:69-168](), [modelscope/utils/model_tag.py:173-184](), [tests/run.py:70-86](), [tests/pipelines/test_word_segmentation.py:29]()

## Docker-Based Continuous Integration

ModelScope implements a sophisticated Docker-based CI pipeline that provides isolated, reproducible test environments with GPU resource management and parallel execution capabilities.

### GitHub Actions CI Pipeline

```mermaid
flowchart TB
    GitHubTrigger["GitHub Push/PR<br/>.github/workflows/citest.yaml"] --> ResetPerms["Reset File Permissions<br/>sudo chown -R"]
    ResetPerms --> Checkout["Checkout Code<br/>actions/checkout@v3"]
    Checkout --> GetChanges["Get Changed Files<br/>git diff --name-only"]
    GetChanges --> SetEnv["Set PR_CHANGED_FILES<br/>Environment Variable"]
    SetEnv --> RunCI["Execute dockerci.sh<br/>Docker Container Orchestration"]
```

### Docker Container Orchestration

```mermaid
flowchart TD
    DockerStart["dockerci.sh<br/>Docker Orchestration"] --> GPULock["Acquire GPU Lock<br/>flock on /tmp/gpu$gpu"]
    
    GPULock --> PullImage["docker pull<br/>\${IMAGE_NAME}:\${IMAGE_VERSION}"]
    PullImage --> CheckDebug{"MODELSCOPE_SDK_DEBUG?"}
    
    CheckDebug -->|"True"| DebugMode["Debug Container Setup<br/>Development Environment"]
    CheckDebug -->|"False"| ReleaseMode["Release Container<br/>Pre-built Environment"]
    
    subgraph "Container Configuration"
        DebugMode --> VolumeMounts["Volume Mounts:<br/>- Code: /Maas-lib<br/>- Cache: /modelscope_cache<br/>- Home: /root"]
        ReleaseMode --> VolumeMounts
        VolumeMounts --> EnvVars["Environment Variables:<br/>- CUDA_VISIBLE_DEVICES<br/>- PR_CHANGED_FILES<br/>- TEST_LEVEL"]
        EnvVars --> GPUConfig["GPU Configuration:<br/>--gpus='device=\$gpu'<br/>--cpuset-cpus=\${cpu_sets_arr[\$idx]}"]
    end
    
    GPUConfig --> ContainerExec["docker run<br/>ci_container_test.sh"]
```

### Container Test Execution

```mermaid
flowchart LR
    ContainerStart["ci_container_test.sh"] --> CheckMode{"MODELSCOPE_SDK_DEBUG?"}
    
    CheckMode -->|"True"| DevSetup["Development Setup"]
    CheckMode -->|"False"| ProdRun["Production Run"]
    
    subgraph "Development Environment Setup"
        DevSetup --> InstallDeps["pip install -r requirements/tests.txt"]
        InstallDeps --> LinterCheck["pre-commit run<br/>--all-files"]
        LinterCheck --> InstallReqs["Install Requirements:<br/>- framework.txt<br/>- audio.txt<br/>- cv.txt<br/>- multi-modal.txt<br/>- nlp.txt<br/>- science.txt"]
        InstallReqs --> InstallPackage["pip install .<br/>Install ModelScope"]
    end
    
    InstallPackage --> CleanCache["rm -rf ~/.cache/torch_extensions"]
    ProdRun --> CleanCache
    CleanCache --> RunTests["Execute Tests<br/>python tests/run.py --subprocess"]
```

### Resource Management

The CI system implements sophisticated resource management:

| Resource | Management Strategy | Configuration |
|----------|-------------------|---------------|
| **GPUs** | File-based locking | `/tmp/gpu$gpu` lock files |
| **CPUs** | Core assignment | `--cpuset-cpus=${cpu_sets_arr[$idx]}` |
| **Memory** | Shared memory | `--shm-size=16gb` |
| **Storage** | Volume mounting | Code, cache, and home directories |

### Environment Variables

Key environment variables control CI behavior:

| Variable | Purpose | Values |
|----------|---------|--------|
| `MODELSCOPE_SDK_DEBUG` | Development vs production mode | `True`/`False` |
| `PR_CHANGED_FILES` | Changed files for smart testing | Space-separated file list |
| `TEST_LEVEL` | Test execution level | `0`/`1`/`2` |
| `CI_TEST` | CI environment flag | `True` |
| `CUDA_VISIBLE_DEVICES` | GPU assignment | Device index |

Sources: [.github/workflows/citest.yaml:39-76](), [.dev_scripts/dockerci.sh:1-86](), [.dev_scripts/ci_container_test.sh:1-50](), [.dev_scripts/dockerci.sh:18-35](), [.dev_scripts/ci_container_test.sh:24-35]()

## Development Utilities

### Profiling

ModelScope includes a profiling utility in `tests/utils/profiler.py` that helps identify performance bottlenecks:

```python
from tests.utils.profiler import enable

# Enable profiling for all pipeline calls
enable()

# Run your code
pipeline_ins = pipeline(task=Tasks.image_classification, model=model_id)
result = pipeline_ins(input=test_image)
```

You can also enable profiling through the test runner:

```bash
python tests/run.py --profile
```

Sources: [tests/utils/profiler.py](), [tests/run.py:637-640]()

### Device Handling

ModelScope provides utilities for handling devices (CPU/GPU) in `modelscope.utils.device`. These ensure that code runs on the appropriate hardware and gracefully handles cases where requested devices are unavailable.

Key functions:

- `verify_device`: Validates a device specification
- `device_placement`: Context manager for placing operations on a specific device
- `create_device`: Creates a PyTorch device object from a specification
- `get_device`: Gets the current device

Example:

```python
from modelscope.utils.device import device_placement
from modelscope.utils.constant import Frameworks

# Run code on GPU if available, fallback to CPU
with device_placement(Frameworks.torch, 'gpu:0'):
    model = Model.from_pretrained(model_id)
```

Sources: [modelscope/utils/device.py:11-119](), [modelscope/pipelines/cv/image_style_transfer_pipeline.py:37-41](), [tests/utils/test_device.py:19-108]()

## Code Style and Linting

ModelScope enforces consistent code style through linting tools, configured in `setup.cfg`:

```ini
[isort]
line_length = 79
multi_line_output = 0

[yapf]
BASED_ON_STYLE = pep8
BLANK_LINE_BEFORE_NESTED_CLASS_OR_DEF = true

[flake8]
max-line-length = 120
select = B,C,E,F,P,T4,W,B9
ignore = F401,F403,F405,F821,W503,E251
```

Linting is run automatically during CI checks, but you can also run it locally with pre-commit:

```bash
pre-commit run --all-files
```

Sources: [setup.cfg:1-28](), [.dev_scripts/ci_container_test.sh:11-22]()

## Conclusion

This document has provided an overview of the development and testing resources available for contributors to ModelScope. By following these guidelines and using the provided tools, you can ensure your contributions maintain the high quality standards of the project.

For more detailed information, see:
- [Testing Framework](#10.1) - Detailed explanation of testing infrastructure
- [Contributing Guide](#10.2) - Comprehensive guidelines for contributing to ModelScope

---

