<!-- source: DeepWiki mcp.deepwiki.com · repo rl-tools/raptor · page 4 Training Pipeline · fetched 2026-12-07 -->

# Training Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [data/foundation-policy-v1-data.tar.gz.part_aa](data/foundation-policy-v1-data.tar.gz.part_aa)
- [data/foundation-policy-v1-data.tar.gz.part_ab](data/foundation-policy-v1-data.tar.gz.part_ab)
- [data/foundation-policy-v1-data.tar.gz.part_ac](data/foundation-policy-v1-data.tar.gz.part_ac)
- [data/foundation-policy-v1-data.tar.gz.part_ad](data/foundation-policy-v1-data.tar.gz.part_ad)
- [media/logo.svg](media/logo.svg)

</details>



## Purpose and Scope

This document provides an overview of the complete training pipeline for the Raptor foundation policy, from initial setup through the generation of the final trained model. The training process consists of two major phases: pre-training of specialist policies on diverse dynamics parameters, and post-training knowledge distillation to create the generalist foundation policy.

For detailed instructions on setting up the training environment, see [Training Environment Setup](#4.1). For in-depth explanations of the individual training phases, see [Pre-Training Phase](#4.2) and [Post-Training Phase](#4.3). For architectural details about the trained policy itself, see [Policy Neural Network Architecture](#5.1).

## Overview

The Raptor foundation policy training pipeline follows a two-stage process designed to create a robust, generalizable quadrotor control policy:

1. **Pre-Training**: Train 1000 individual specialist policies, each optimized for a specific set of quadrotor dynamics parameters (mass, inertia, motor characteristics, etc.)
2. **Post-Training**: Distill knowledge from all specialist policies into a single foundation policy through supervised learning

This approach enables the final policy to generalize across a wide range of quadrotor configurations without requiring explicit knowledge of the dynamics parameters at inference time.

**Sources:** [README.md:179-226]()

## Training Pipeline Architecture

```mermaid
flowchart TB
    subgraph "Stage 0: Setup"
        CloneRepo["Clone raptor repository"]
        InitSubmodules["git submodule update --init"]
        ExtractData["Extract foundation-policy-v1-data.tar.gz"]
        BuildDocker["Build Docker image<br/>(optional)"]
    end
    
    subgraph "Stage 1: Build Executables"
        CMakeConfig["CMake configuration<br/>MKL/Accelerate backend<br/>HDF5, JSON, TensorBoard enabled"]
        BuildTargets["Build targets:<br/>- foundation_policy_pre_training_sample_dynamics_parameters<br/>- foundation_policy_pre_training<br/>- foundation_policy_post_training"]
    end
    
    subgraph "Stage 2: Pre-Training"
        SampleDynamics["foundation_policy_pre_training_sample_dynamics_parameters<br/>Generates 1000 JSON configs"]
        ParallelTraining["Parallel execution:<br/>foundation_policy_pre_training<br/>./src/foundation_policy/dynamics_parameters/{0..999}.json"]
        TeacherCheckpoints["1000 teacher checkpoints<br/>Stored in experiments/ directory"]
    end
    
    subgraph "Stage 3: Post-Training"
        LoadCheckpoints["Load teacher checkpoints<br/>from foundation-policy-v1-data or<br/>newly trained checkpoints"]
        Distillation["Knowledge distillation:<br/>foundation_policy_post_training"]
        FinalPolicy["Raptor foundation policy<br/>Exported as checkpoint"]
    end
    
    CloneRepo --> InitSubmodules
    InitSubmodules --> ExtractData
    ExtractData --> BuildDocker
    BuildDocker --> CMakeConfig
    CMakeConfig --> BuildTargets
    BuildTargets --> SampleDynamics
    SampleDynamics --> ParallelTraining
    ParallelTraining --> TeacherCheckpoints
    TeacherCheckpoints --> LoadCheckpoints
    ExtractData -.->|"Alternative teacher source"| LoadCheckpoints
    LoadCheckpoints --> Distillation
    Distillation --> FinalPolicy
```

**Sources:** [README.md:179-226]()

## Data Flow and Artifacts

```mermaid
flowchart LR
    subgraph "Input Data"
        DynamicsSpace["Dynamics Parameter Space<br/>mass, inertia, motor coefficients<br/>center of mass offset, etc."]
        ArchiveData["foundation-policy-v1-data.tar.gz<br/>Pre-trained teacher checkpoints<br/>(optional)"]
    end
    
    subgraph "Pre-Training Artifacts"
        JSONConfigs["1000 JSON files<br/>./src/foundation_policy/dynamics_parameters/"]
        TeacherPolicies["1000 Teacher Checkpoints<br/>experiments/YYYY-MM-DD_HH-MM-SS/<br/>checkpoint_*.h5"]
        CheckpointList["checkpoints_*.txt<br/>List of checkpoint paths"]
    end
    
    subgraph "Post-Training Artifacts"
        DistilledPolicy["Foundation Policy Checkpoint<br/>Single trained network"]
        ExportedBlob["Exported C++ blob<br/>blob/policy.h"]
        PythonPackage["Python package<br/>foundation-policy"]
    end
    
    DynamicsSpace --> JSONConfigs
    JSONConfigs --> TeacherPolicies
    TeacherPolicies --> CheckpointList
    ArchiveData -.->|"Alternative"| CheckpointList
    CheckpointList --> DistilledPolicy
    DistilledPolicy --> ExportedBlob
    DistilledPolicy --> PythonPackage
```

**Sources:** [README.md:179-226]()

## Build Targets and Executables

The training pipeline relies on three main executables built from the `rl-tools` submodule:

| Executable | Purpose | Input | Output |
|------------|---------|-------|--------|
| `foundation_policy_pre_training_sample_dynamics_parameters` | Sample 1000 sets of dynamics parameters from defined distributions | None | 1000 JSON files in `./src/foundation_policy/dynamics_parameters/` |
| `foundation_policy_pre_training` | Train a specialist policy for specific dynamics | Single JSON config file | Policy checkpoint (HDF5 format) in `experiments/` directory |
| `foundation_policy_post_training` | Distill knowledge from teacher policies | Checkpoint list file | Final foundation policy checkpoint |

### CMake Configuration

The build process requires specific CMake flags to enable necessary backends and features:

```bash
cmake -S /rl-tools -B /build \
  -DCMAKE_BUILD_TYPE=Release \
  -DRL_TOOLS_BACKEND_ENABLE_MKL=ON \          # Or ACCELERATE on macOS
  -DRL_TOOLS_ENABLE_TARGETS=ON \
  -DRL_TOOLS_EXPERIMENTAL=ON \
  -DRL_TOOLS_ENABLE_HDF5=ON \                 # For checkpoint I/O
  -DRL_TOOLS_ENABLE_JSON=ON \                 # For config parsing
  -DRL_TOOLS_ENABLE_TENSORBOARD=ON            # For training logging
```

**Sources:** [README.md:209-211](), [README.md:234]()

## Training Execution Workflow

```mermaid
sequenceDiagram
    participant User
    participant SampleExec as "foundation_policy_pre_training_sample_dynamics_parameters"
    participant PreTrainExec as "foundation_policy_pre_training"
    participant PostTrainExec as "foundation_policy_post_training"
    participant FileSystem as "File System"
    
    User->>SampleExec: Execute (no args)
    SampleExec->>FileSystem: Write 1000 JSON configs<br/>(0.json to 999.json)
    SampleExec-->>User: Complete
    
    User->>PreTrainExec: Execute with seq 0..999 | xargs
    loop For each config 0-999
        PreTrainExec->>FileSystem: Read dynamics_parameters/{i}.json
        PreTrainExec->>PreTrainExec: Train specialist policy
        PreTrainExec->>FileSystem: Write checkpoint_*.h5
    end
    PreTrainExec-->>User: 1000 checkpoints created
    
    User->>FileSystem: Run extract_checkpoints.sh
    FileSystem-->>User: Generate checkpoints_{experiment}.txt
    
    User->>PostTrainExec: Execute (reads checkpoint list)
    PostTrainExec->>FileSystem: Load all teacher checkpoints
    PostTrainExec->>PostTrainExec: Knowledge distillation
    PostTrainExec->>FileSystem: Write final policy checkpoint
    PostTrainExec-->>User: Foundation policy ready
```

**Sources:** [README.md:213-225]()

## Parallel Training Execution

The pre-training phase trains 1000 policies in parallel using shell command parallelization:

```bash
# Set experiment identifier
export RL_TOOLS_EXTRACK_EXPERIMENT=$(date '+%Y-%m-%d_%H-%M-%S')

# Sample dynamics parameters
/build/src/foundation_policy/foundation_policy_pre_training_sample_dynamics_parameters

# Train all 1000 policies in parallel
seq 0 999 | xargs -I {} /build/src/foundation_policy/foundation_policy_pre_training \
  ./src/foundation_policy/dynamics_parameters/{}.json
```

Each invocation of `foundation_policy_pre_training` trains a single policy with its specific dynamics configuration. The `xargs` command parallelizes execution across available CPU cores, with each process reading its assigned JSON configuration file.

**Sources:** [README.md:213-216]()

## Using Pre-Trained Teacher Checkpoints

The repository includes pre-trained teacher checkpoints in the `foundation-policy-v1-data` archive, which can be used directly for post-training without running the pre-training phase:

```bash
# Extract pre-trained checkpoints
cat data/foundation-policy-v1-data.tar.gz.part_* > data/foundation-policy-v1-data.tar.gz
cd rl-tools
tar -xvf ../data/foundation-policy-v1-data.tar.gz

# Run post-training with pre-existing teachers
/build/src/foundation_policy/foundation_policy_post_training
```

Alternatively, to use newly trained checkpoints from `foundation_policy_pre_training`:

```bash
# Extract checkpoint paths from new experiment
cd rl-tools/src/foundation_policy
./extract_checkpoints.sh > checkpoints_$RL_TOOLS_EXTRACK_EXPERIMENT.txt

# Update post_training/main.cpp to reference new checkpoint list
# Change experiment name and directory from '1k-experiments' to 'experiments'
```

**Sources:** [README.md:190-225]()

## Platform-Specific Considerations

### Linux (Docker)

The recommended approach uses Docker with Intel MKL backend:

```bash
# Build Docker image (optional - available on Docker Hub)
cd rl-tools/docker
./build_all.sh

# Run training in container
docker run -it --rm \
  -v $(pwd)/rl-tools:/rl-tools \
  -v data:/data \
  rltools/rltools:ubuntu24.04_mkl_gcc_base
```

**Sources:** [README.md:197-206]()

### macOS

Native builds on macOS use Apple Accelerate instead of Intel MKL:

```bash
cd rl-tools
mkdir build
cd build
cmake .. \
  -DCMAKE_BUILD_TYPE=Release \
  -DRL_TOOLS_BACKEND_ENABLE_ACCELERATE=ON \
  -DRL_TOOLS_ENABLE_TARGETS=ON \
  -DRL_TOOLS_EXPERIMENTAL=ON \
  -DRL_TOOLS_ENABLE_HDF5=ON \
  -DRL_TOOLS_ENABLE_JSON=ON \
  -DRL_TOOLS_ENABLE_TENSORBOARD=ON
```

**Sources:** [README.md:228-237]()

## Training Data Structure

```mermaid
graph TB
    subgraph "foundation-policy-v1-data Archive"
        Archive["foundation-policy-v1-data.tar.gz<br/>(split into parts: part_aa, part_ab, part_ac)"]
    end
    
    subgraph "Extracted Structure"
        Experiments["1k-experiments/<br/>directory"]
        Checkpoints["checkpoint_000.h5<br/>checkpoint_001.h5<br/>...<br/>checkpoint_999.h5"]
        Configs["Config JSON files<br/>(if included)"]
    end
    
    subgraph "Post-Training Configuration"
        MainCpp["post_training/main.cpp<br/>References checkpoint list"]
        CheckpointTxt["checkpoints_*.txt<br/>List of checkpoint paths"]
    end
    
    Archive --> Experiments
    Experiments --> Checkpoints
    Experiments --> Configs
    Checkpoints --> CheckpointTxt
    CheckpointTxt --> MainCpp
```

**Sources:** [README.md:190-194](), [README.md:220-225](), [data/foundation-policy-v1-data.tar.gz.part_aa](), [data/foundation-policy-v1-data.tar.gz.part_ac]()

## Output Artifacts

After successful training, the pipeline produces:

1. **Policy Checkpoint**: HDF5 file containing the trained neural network weights and architecture
2. **Experiment Logs**: TensorBoard-compatible training metrics and statistics
3. **Configuration Record**: JSON files documenting the exact training configuration used

These artifacts can then be exported for deployment:

- **C++ Deployment**: Policy exported as header file (`blob/policy.h`) for embedded systems
- **Python Package**: Policy packaged as `foundation-policy` for simulation and research use

For details on how these artifacts are deployed, see [C++ Embedded Deployment](#3.2) and [Python API](#3.1).

**Sources:** [README.md:179-226]()

---

