<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/spatten · page 2 Getting Started · fetched 2026-11-22 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [setup.py](setup.py)

</details>



This page provides an overview of how to set up and run SpAtten for the first time. SpAtten offers two main usage paths: (1) **software-based LLM inference** using the `spatten_llm` Python package for running optimized Llama models, and (2) **hardware simulation** for cycle-accurate performance evaluation of the SpAtten accelerator. 

For detailed installation steps, see [Software Installation](#2.1). For running the Llama chatbot, see [Running SpAtten Llama Chatbot](#2.2). For hardware simulation environment setup, see [Hardware Simulation Setup](#2.3).

## Setup Overview

SpAtten provides two independent usage modes, each with different prerequisites and setup procedures:

```mermaid
graph TB
    START["SpAtten Repository"]
    
    subgraph SOFTWARE["Software Path: LLM Inference"]
        SW_PREREQ["Prerequisites:<br/>- Python 3.8<br/>- CUDA-capable GPU<br/>- conda/pip"]
        SW_SETUP["Setup:<br/>1. Create conda environment<br/>2. Install PyTorch & transformers<br/>3. Install spatten_llm package"]
        SW_RUN["Run:<br/>run_spatten_llama.py"]
        SW_OUT["Output:<br/>Interactive Llama chatbot<br/>with KV cache pruning"]
    end
    
    subgraph HARDWARE["Hardware Path: RTL Simulation"]
        HW_PREREQ["Prerequisites:<br/>- Verilator v4.218<br/>- SBT (Scala)<br/>- GCC/G++ >= 12, CMake"]
        HW_SETUP["Setup:<br/>1. Build Ramulator2<br/>2. Build DPI interface<br/>3. Prepare workload CSV"]
        HW_RUN["Run:<br/>run_spatten_hardware.py"]
        HW_OUT["Output:<br/>Performance metrics<br/>in summary.txt"]
    end
    
    START --> SOFTWARE
    START --> HARDWARE
    
    SW_PREREQ --> SW_SETUP
    SW_SETUP --> SW_RUN
    SW_RUN --> SW_OUT
    
    HW_PREREQ --> HW_SETUP
    HW_SETUP --> HW_RUN
    HW_RUN --> HW_OUT
```

**Sources:** [README.md:39-88]()

## Prerequisites Comparison

The following table summarizes the prerequisites for each usage path:

| Component | Software Path | Hardware Path |
|-----------|--------------|---------------|
| **Python** | 3.8 | 3.x (for orchestration) |
| **CUDA/GPU** | Required for inference | Not required |
| **Verilator** | Not required | v4.218 (specific version) |
| **Scala/SBT** | Not required | Required for Scala compilation |
| **C/C++ Compiler** | Not required | gcc/g++ >= 12 |
| **CMake** | Not required | Required for Ramulator2 |
| **PyTorch** | Required (latest) | Not required |
| **Transformers** | 4.33.0 | Not required |
| **Disk Space** | ~5 GB (model weights) | ~10 GB (build artifacts) |

**Sources:** [README.md:41-67]()

## Software Setup Flow

The software path enables running the SpAtten-optimized Llama inference with dynamic KV cache pruning:

```mermaid
graph TB
    START_SW["Start Software Setup"]
    
    CONDA_CREATE["conda create -yn spatten python=3.8<br/>(Create isolated environment)"]
    CONDA_ACTIVATE["conda activate spatten<br/>(Activate environment)"]
    
    INSTALL_TORCH["pip install torch torchvision torchaudio<br/>(Install PyTorch framework)"]
    INSTALL_DEPS["pip install transformers==4.33.0<br/>accelerate datasets evaluate<br/>wandb scikit-learn scipy sentencepiece<br/>(Install ML dependencies)"]
    
    INSTALL_SPATTEN["python setup.py develop<br/>(Install spatten_llm package)"]
    
    VERIFY_SW["Verify: import spatten_llm"]
    
    READY_RUN["Ready to run:<br/>run_spatten_llama.py"]
    
    START_SW --> CONDA_CREATE
    CONDA_CREATE --> CONDA_ACTIVATE
    CONDA_ACTIVATE --> INSTALL_TORCH
    INSTALL_TORCH --> INSTALL_DEPS
    INSTALL_DEPS --> INSTALL_SPATTEN
    INSTALL_SPATTEN --> VERIFY_SW
    VERIFY_SW --> READY_RUN
```

### Software Setup Commands

```bash
# Step 1: Create and activate conda environment
conda create -yn spatten python=3.8
conda activate spatten

# Step 2: Install PyTorch and dependencies
pip install torch torchvision torchaudio
pip install transformers==4.33.0 accelerate datasets evaluate wandb scikit-learn scipy sentencepiece

# Step 3: Install spatten_llm package in development mode
python setup.py develop

# Step 4: Verify installation
python -c "import spatten_llm; print('SpAtten software installation successful')"
```

**Sources:** [README.md:41-49](), [setup.py:1-6]()

## Hardware Setup Flow

The hardware path enables cycle-accurate RTL simulation of the SpAtten accelerator:

```mermaid
graph TB
    START_HW["Start Hardware Setup"]
    
    CHECK_VERILATOR["Check Verilator v4.218<br/>(Required for RTL simulation)"]
    CHECK_SBT["Check SBT installed<br/>(Required for Scala build)"]
    CHECK_COMPILER["Check gcc/g++ >= 12<br/>and cmake<br/>(Required for C/C++ builds)"]
    
    BUILD_RAMULATOR["cd spatten_hardware/hardware/<br/>third_party/ramulator2<br/>mkdir build && cd build<br/>cmake .. -DCMAKE_BUILD_TYPE=RelWithDebInfo<br/>make<br/>(Build Ramulator2 memory simulator)"]
    
    BUILD_DPI["cd hardware/dpi<br/>make<br/>(Build DPI-C bridge library)"]
    
    PREPARE_WORKLOAD["Prepare workload CSV<br/>(Example: hardware/workloads/<br/>summary-gpt2-small-wikitext2-per8.csv)"]
    
    VERIFY_HW["Verify: Check for<br/>libramulator.so and<br/>libDRAMSimDPI.so"]
    
    READY_SIM["Ready to run:<br/>run_spatten_hardware.py"]
    
    START_HW --> CHECK_VERILATOR
    START_HW --> CHECK_SBT
    START_HW --> CHECK_COMPILER
    
    CHECK_VERILATOR --> BUILD_RAMULATOR
    CHECK_SBT --> BUILD_RAMULATOR
    CHECK_COMPILER --> BUILD_RAMULATOR
    
    BUILD_RAMULATOR --> BUILD_DPI
    BUILD_DPI --> PREPARE_WORKLOAD
    PREPARE_WORKLOAD --> VERIFY_HW
    VERIFY_HW --> READY_SIM
```

### Hardware Setup Commands

```bash
# Step 1: Verify prerequisites
verilator --version  # Should show v4.218
sbt --version        # Should show SBT 1.x
gcc --version        # Should be >= 12
cmake --version      # Should be >= 3.x

# Step 2: Build Ramulator2 memory simulator
cd spatten_hardware/hardware/third_party/ramulator2
mkdir build
cd build
cmake .. -DCMAKE_BUILD_TYPE=RelWithDebInfo
make
cd ../../../..

# Step 3: Build DPI-C interface library
cd hardware/dpi
make
cd ../..

# Step 4: Verify build artifacts
ls spatten_hardware/hardware/third_party/ramulator2/build/libramulator.so
ls spatten_hardware/hardware/dpi/libDRAMSimDPI.so

# Step 5: Run simulation with example workload
python3 run_spatten_hardware.py hardware/workloads/summary-gpt2-small-wikitext2-per8.csv
```

**Sources:** [README.md:61-88]()

## File System Layout

After successful setup, your repository should contain the following key files and directories:

```mermaid
graph TD
    ROOT["Repository Root"]
    
    ROOT --> SW_FILES["Software Files"]
    ROOT --> HW_FILES["Hardware Files"]
    ROOT --> CONFIG["Configuration Files"]
    
    SW_FILES --> SETUP["setup.py<br/>(Package definition)"]
    SW_FILES --> RUN_LLAMA["run_spatten_llama.py<br/>(Llama inference entry point)"]
    SW_FILES --> SPATTEN_LLM["spatten_llm/<br/>(Python package source)"]
    
    HW_FILES --> RUN_HW["run_spatten_hardware.py<br/>(Simulation orchestrator)"]
    HW_FILES --> HW_DIR["spatten_hardware/hardware/"]
    
    HW_DIR --> SCALA_SRC["src/main/scala/spatten/<br/>(SpinalHDL source)"]
    HW_DIR --> TEST_SCALA["src/test/scala/<br/>(TestSpAtten.scala)"]
    HW_DIR --> DPI_DIR["dpi/<br/>(DPI-C bridge, Makefile)"]
    HW_DIR --> RAMULATOR["third_party/ramulator2/<br/>(Memory simulator)"]
    HW_DIR --> WORKLOADS["workloads/<br/>(CSV workload files)"]
    
    CONFIG --> BUILD_SBT["spatten_hardware/hardware/<br/>build.sbt"]
    CONFIG --> RAM_CONFIG["spatten_hardware/hardware/<br/>ramulator_config.yaml"]
```

**Sources:** [README.md:58-100](), [setup.py:1-6]()

## Quick Start Commands Summary

### Software Quick Start

```bash
# Run SpAtten Llama chatbot (requires GPU)
CUDA_VISIBLE_DEVICES=0 python run_spatten_llama.py --enable_spatten
```

This command launches an interactive Llama chatbot with SpAtten optimizations enabled. The `--enable_spatten` flag activates KV cache token pruning during inference.

**Sources:** [README.md:52-55]()

### Hardware Quick Start

```bash
# Run hardware simulation with example workload
python3 run_spatten_hardware.py hardware/workloads/summary-gpt2-small-wikitext2-per8.csv

# Check results
cat spatten.workdir/summary.txt
```

This command compiles the SpAtten RTL design, generates Verilog, runs Verilator simulation with Ramulator2 memory model, and produces performance metrics.

**Sources:** [README.md:85-89]()

## Verification Steps

After setup, verify your installation with the following checks:

### Software Verification

| Check | Command | Expected Output |
|-------|---------|-----------------|
| Python environment | `conda info --envs \| grep spatten` | Shows active spatten environment |
| spatten_llm package | `python -c "import spatten_llm"` | No errors |
| Transformers version | `python -c "import transformers; print(transformers.__version__)"` | `4.33.0` |
| CUDA availability | `python -c "import torch; print(torch.cuda.is_available())"` | `True` (if GPU present) |

### Hardware Verification

| Check | Command | Expected Output |
|-------|---------|-----------------|
| Verilator version | `verilator --version` | `Verilator 4.218` |
| SBT installed | `sbt sbtVersion` | Shows version info |
| Ramulator2 library | `ls spatten_hardware/hardware/third_party/ramulator2/build/libramulator.so` | File exists |
| DPI library | `ls spatten_hardware/hardware/dpi/libDRAMSimDPI.so` | File exists |
| Workload files | `ls hardware/workloads/*.csv` | Shows CSV files |

**Sources:** [README.md:41-88]()

## Understanding the Outputs

### Software Output
When running `run_spatten_llama.py`, you will see:
- Model loading progress (downloading weights if first run)
- Interactive prompt for entering questions
- Generated responses with SpAtten optimizations applied
- Performance metrics (tokens/second, memory usage)

### Hardware Output
When running `run_spatten_hardware.py`, the simulation creates a working directory `spatten.workdir/` containing:

| File | Description |
|------|-------------|
| `summary.txt` | Overall performance metrics (cycles, latency, throughput) |
| `sram-stats.txt` | Buffer access statistics and utilization |
| `spatten.fst` | Waveform file (if enabled, for debugging) |

**Sources:** [README.md:52-89]()

## Troubleshooting Common Issues

### Software Issues

**Issue:** `ImportError: No module named spatten_llm`
- **Solution:** Run `python setup.py develop` from repository root

**Issue:** CUDA out of memory
- **Solution:** Reduce batch size or use smaller model variant

**Issue:** Transformers version mismatch
- **Solution:** `pip install transformers==4.33.0 --force-reinstall`

### Hardware Issues

**Issue:** Verilator assertion failures on startup
- **Solution:** Ensure you're using exactly v4.218, not a newer version (see [README.md:64]())

**Issue:** `libramulator.so: cannot open shared object file`
- **Solution:** Rebuild Ramulator2 from scratch, check cmake output for errors

**Issue:** SBT compilation fails
- **Solution:** Check Java version (needs Java 8 or 11), verify network connectivity for dependency downloads

**Sources:** [README.md:61-88]()

## Next Steps

After completing the setup, proceed to:

- **[Software Installation](#2.1)** - Detailed installation instructions and dependency explanations
- **[Running SpAtten Llama Chatbot](#2.2)** - In-depth tutorial on using the software inference
- **[Hardware Simulation Setup](#2.3)** - Comprehensive guide to hardware simulation environment

For understanding the system architecture before running simulations, see:
- **[Overview](#1)** - High-level system architecture and key concepts
- **[Software Guide](#3)** - Learn about KV cache optimization and token pruning strategies
- **[Hardware Architecture](#4)** - Understand the accelerator pipeline and components
- **[Simulation and Testing](#5)** - Advanced simulation configuration and workload generation

**Sources:** [README.md:1-135]()

---

