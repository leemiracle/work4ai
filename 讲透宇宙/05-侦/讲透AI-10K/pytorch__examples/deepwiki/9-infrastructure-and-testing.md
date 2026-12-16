<!-- source: DeepWiki mcp.deepwiki.com · repo pytorch/examples · page 9 Infrastructure and Testing · fetched 2026-11-19 -->

# Infrastructure and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/main_cpp.yml](.github/workflows/main_cpp.yml)
- [.github/workflows/main_python.yml](.github/workflows/main_python.yml)
- [cpp/custom-dataset/CMakeLists.txt](cpp/custom-dataset/CMakeLists.txt)
- [dcgan/main.py](dcgan/main.py)
- [dcgan/requirements.txt](dcgan/requirements.txt)
- [gat/requirements.txt](gat/requirements.txt)
- [gcn/requirements.txt](gcn/requirements.txt)
- [imagenet/requirements.txt](imagenet/requirements.txt)
- [language_translation/requirements.txt](language_translation/requirements.txt)
- [mnist/requirements.txt](mnist/requirements.txt)
- [mnist_forward_forward/requirements.txt](mnist_forward_forward/requirements.txt)
- [mnist_hogwild/requirements.txt](mnist_hogwild/requirements.txt)
- [mnist_rnn/requirements.txt](mnist_rnn/requirements.txt)
- [run_cpp_examples.sh](run_cpp_examples.sh)
- [run_python_examples.sh](run_python_examples.sh)
- [siamese_network/README.md](siamese_network/README.md)
- [siamese_network/main.py](siamese_network/main.py)
- [siamese_network/requirements.txt](siamese_network/requirements.txt)

</details>



This document provides a detailed overview of the infrastructure and testing systems used in the PyTorch Examples repository. It covers the run scripts used for executing examples, continuous integration workflows, and how the repository ensures code quality through automated testing.

## Overview

The PyTorch Examples repository contains a comprehensive infrastructure for executing and testing the various machine learning examples. This infrastructure consists of shell scripts for running Python and C++ examples, continuous integration workflows, and standardized approaches for dependency management.

```mermaid
graph TD
    infra["Infrastructure & Testing"] --> RunScripts["Run Scripts"]
    infra --> CI["CI/CD Workflows"]
    infra --> DependencyMgmt["Dependency Management"]
    
    RunScripts --> PythonRun["run_python_examples.sh"]
    RunScripts --> CppRun["run_cpp_examples.sh"]
    
    PythonRun --> PythonExamples["MNIST, ImageNet, DCGAN, etc."]
    CppRun --> CppExamples["MNIST-CPP, Regression, etc."]
    
    CI --> GHActions["GitHub Actions"]
    GHActions --> PythonCI["main_python.yml"]
    GHActions --> CppCI["main_cpp.yml"]
    
    DependencyMgmt --> ReqFiles["requirements.txt files"]
    DependencyMgmt --> InstallDeps["install_deps function"]
```

Sources: [run_python_examples.sh](), [run_cpp_examples.sh](), [.github/workflows/main_python.yml](), [.github/workflows/main_cpp.yml](), [mnist/requirements.txt]()

## Run Scripts

The repository provides specialized scripts to run the examples in various languages and configurations. These scripts serve both as utilities for users and as the basis for automated testing.

### Python Examples Runner

The `run_python_examples.sh` script is the primary tool for executing Python-based examples. It serves as an integration test runner that executes each example with minimal iterations to verify functionality rather than achieve optimal training results.

```mermaid
flowchart TD
    start["Start run_python_examples.sh"] --> checkArgs["Parse Arguments"]
    checkArgs --> setupCUDA["Detect CUDA Availability"]
    setupCUDA --> runExamples["Run Selected Examples"]
    runExamples --> |"For each example"| exampleFunc["Example Function"]
    exampleFunc --> |"Execute with\n--dry-run or\nminimal epochs"| checkSuccess["Check Success"]
    checkSuccess --> |"Success"| nextExample["Next Example"]
    checkSuccess --> |"Failure"| recordError["Record Error"]
    nextExample --> |"More examples"| exampleFunc
    nextExample --> |"All done"| finish["Finish"]
    recordError --> nextExample
    finish --> |"No errors"| exitSuccess["Exit Success"]
    finish --> |"Has errors"| exitFailure["Exit Failure"]
```

Sources: [run_python_examples.sh:1-37](), [run_python_examples.sh:188-231]()

The script includes functions for each example type, which:
1. Navigate to the appropriate directory
2. Execute the example with appropriate arguments
3. Check for successful execution
4. Optionally handle data downloads or preprocessing

For example, the DCGAN example function:

```mermaid
flowchart LR
    dcganFunc["dcgan()"] --> start["start()"]
    start --> execPython["python main.py\n--dataset fake --cuda/--mps\n--dry-run"]
    execPython --> |"Success"| return["Return"]
    execPython --> |"Failure"| error["error()"]
```

Sources: [run_python_examples.sh:33-36](), [dcgan/main.py:16-36]()

### C++ Examples Runner

The `run_cpp_examples.sh` script handles C++ examples, which require compilation before execution. It manages the build process using CMake and handles LibTorch dependency installation.

```mermaid
flowchart TD
    start["Start run_cpp_examples.sh"] --> checkArgs["Parse Arguments"]
    checkArgs --> getLibTorch["Download LibTorch (if needed)"]
    getLibTorch --> runExamples["Run Selected Examples"]
    runExamples --> |"For each example"| exampleFunc["Example Function"]
    exampleFunc --> createBuild["Create build directory"]
    createBuild --> runCMake["Run CMake with LibTorch path"]
    runCMake --> runMake["Run make"]
    runMake --> |"Success"| execExample["Execute Compiled Example"]
    runMake --> |"Failure"| recordError["Record Error"]
    execExample --> |"Success"| nextExample["Next Example"]
    execExample --> |"Failure"| recordError
    nextExample --> |"More examples"| exampleFunc
    nextExample --> |"All done"| cleanup["Clean up builds (optional)"]
```

Sources: [run_cpp_examples.sh:1-60](), [run_cpp_examples.sh:156-183]()

Key features:
- Downloads and extracts LibTorch if not present
- Configures build environment with CMake
- Manages build artifacts
- Includes a clean-up function to remove temporary files

## Continuous Integration

The repository uses GitHub Actions for continuous integration to ensure examples remain functional as both PyTorch and the examples evolve.

### Python CI Workflow

```mermaid
flowchart TD
    start["GitHub Workflow: main_python.yml"] --> triggers["Triggers:\n- Push to main\n- Pull requests\n- Daily schedule"]
    triggers --> setup["Setup Environment:\n- Ubuntu Latest\n- Python 3.10"]
    setup --> installPyTorch["Install PyTorch (CPU)"]
    installPyTorch --> runTests["Run Tests:\n./run_python_examples.sh install_deps,run_all,clean"]
    runTests --> |"Success"| finish["Workflow Success"]
    runTests --> |"Failure"| check["Check if scheduled run"]
    check --> |"Yes"| createIssue["Create GitHub Issue"]
    check --> |"No"| failWorkflow["Workflow Failure"]
```

Sources: [.github/workflows/main_python.yml:1-42]()

Key aspects:
- Runs on Ubuntu latest with Python 3.10
- Installs CPU-only PyTorch to avoid CUDA dependency in CI
- Uses the same `run_python_examples.sh` script as users would
- Creates a GitHub issue on failures from scheduled runs to alert maintainers

### C++ CI Workflow

```mermaid
flowchart TD
    start["GitHub Workflow: main_cpp.yml"] --> triggers["Triggers:\n- Push to main\n- Pull requests\n- Daily schedule"]
    triggers --> setup["Setup Environment:\n- Ubuntu Latest\n- Python 3.11"]
    setup --> installDeps["Install Dependencies:\n- CMake\n- g++\n- MKL\n- OpenCV\n- argparse"]
    installDeps --> runTests["Run Tests:\n./run_cpp_examples.sh get_libtorch,run_all,clean"]
    runTests --> |"Success"| finish["Workflow Success"]
    runTests --> |"Failure"| failWorkflow["Workflow Failure"]
```

Sources: [.github/workflows/main_cpp.yml:1-56]()

Key aspects:
- Installs system dependencies required for C++ examples
- Downloads and builds necessary libraries like argparse
- Uses the same `run_cpp_examples.sh` script as users would

## Testing Approach

The repository employs a pragmatic testing approach focused on ensuring examples run without errors rather than validating specific training outcomes.

### Dry-Run Mode

Many examples support a `--dry-run` argument that enables quick testing without full training:

```mermaid
flowchart LR
    dryRun["--dry-run argument"] --> |"Added to"| exampleScript["Example script"]
    exampleScript --> |"Checks flag"| skipTrain["Skip full training loop"]
    skipTrain --> quickVal["Run minimal validation"]
```

Sources: [dcgan/main.py:25-29](), [run_python_examples.sh:71-72](), [siamese_network/main.py:254-255]()

Examples of dry-run implementation:
- DCGAN: Performs a single training iteration
- MNIST: Runs with a single epoch
- Siamese Network: Performs a single pass through data

### Minimal Epochs

For examples without dry-run support, minimal epochs (typically 1) are specified:

```mermaid
flowchart LR
    runScript["Run script"] --> |"Sets"| minEpochs["--epochs 1"]
    minEpochs --> exampleScript["Example script"]
    exampleScript --> quickTrain["Run minimal training"]
```

Sources: [run_python_examples.sh:59](), [run_python_examples.sh:146-147]()

## Dependency Management

Each example typically includes a `requirements.txt` file specifying its dependencies.

### Example Requirements Files

A standard pattern for requirements files across examples:

```
torch
torchvision==0.20.0
```

With additional dependencies as needed per example:
- language_translation: adds `torchtext`, `spacy`, `portalocker`
- gat/gcn: adds `requests`, `numpy<2`
- dcgan: adds `lmdb`

Sources: [mnist/requirements.txt](), [language_translation/requirements.txt](), [gat/requirements.txt](), [dcgan/requirements.txt]()

### Dependency Installation in CI

The CI workflow and run scripts support an `install_deps` function that installs requirements for all examples before running tests.

```mermaid
flowchart TD
    installDeps["install_deps function"] --> |"For each example"| checkReqs["Check for requirements.txt"]
    checkReqs --> |"Found"| pipInstall["pip install -r requirements.txt"]
    checkReqs --> |"Not found"| skipInstall["Skip installation"]
    pipInstall --> |"Special cases"| installSpacy["Install spacy models for NLP examples"]
```

Sources: [.github/workflows/main_python.yml:24-30](), [run_python_examples.sh:64-66](), [run_python_examples.sh:106-107]()

## Clean-up Functionality

Both run scripts include a `clean` function to remove generated artifacts after testing.

```mermaid
flowchart LR
    cleanFunc["clean() function"] --> removeArtifacts["Remove:\n- Generated models\n- Downloaded datasets\n- Output images\n- Temporary files"]
    removeArtifacts --> gitCheckout["Git checkout modified files"]
```

Sources: [run_python_examples.sh:160-186](), [run_cpp_examples.sh:145-154]()

This ensures:
- Repository remains clean after test runs
- Subsequent test runs start with a consistent state
- CI environments don't accumulate large artifacts

## Putting it All Together

The complete infrastructure system works as follows:

```mermaid
flowchart TD
    user["User or CI"] --> runScript["Run Script\n(run_python_examples.sh or run_cpp_examples.sh)"]
    runScript --> installDeps["Install Dependencies (optional)"]
    installDeps --> runExamples["Run Examples"]
    runExamples --> |"For each example"| setupExample["Setup Example Environment"]
    setupExample --> execExample["Execute with Minimal Settings"]
    execExample --> |"Success"| nextExample["Next Example"]
    execExample --> |"Failure"| recordError["Record Error"]
    nextExample --> |"More examples"| setupExample
    nextExample --> |"All examples done"| clean["Clean Up (optional)"]
    recordError --> nextExample
    clean --> report["Report Success/Failure"]
```

Sources: [run_python_examples.sh:212-232](), [run_cpp_examples.sh:166-183]()

This infrastructure enables:
- Efficient testing of all examples
- Consistent environment setup
- Regular validation through CI
- Easy extensibility when adding new examples

---

