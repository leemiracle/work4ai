<!-- source: DeepWiki mcp.deepwiki.com · repo ostris/ai-toolkit · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [config/examples/train_lora_flux_24gb.yaml](config/examples/train_lora_flux_24gb.yaml)
- [config/examples/train_lora_flux_schnell_24gb.yaml](config/examples/train_lora_flux_schnell_24gb.yaml)
- [extensions_built_in/diffusion_models/__init__.py](extensions_built_in/diffusion_models/__init__.py)
- [info.py](info.py)
- [jobs/BaseJob.py](jobs/BaseJob.py)
- [jobs/TrainJob.py](jobs/TrainJob.py)
- [jobs/__init__.py](jobs/__init__.py)
- [jobs/process/BaseProcess.py](jobs/process/BaseProcess.py)
- [jobs/process/BaseTrainProcess.py](jobs/process/BaseTrainProcess.py)
- [jobs/process/__init__.py](jobs/process/__init__.py)
- [requirements.txt](requirements.txt)
- [run.py](run.py)
- [toolkit/config.py](toolkit/config.py)
- [toolkit/job.py](toolkit/job.py)
- [toolkit/metadata.py](toolkit/metadata.py)

</details>



AI Toolkit is an all-in-one training suite for diffusion models, designed to support the latest image, video, and audio models on consumer-grade hardware [README.md:1-3](). It provides both a command-line interface and a web-based GUI for training LoRAs, fine-tuning models, and generating content [README.md:3](). The toolkit is built to be easy to use while offering comprehensive features for advanced users [README.md:3]().

**Key Capabilities:**
- **Wide Model Support**: Supports a vast range of architectures including FLUX.1/2, Wan 2.1/2.2, Stable Diffusion (1.5, XL), LTX-2, Lumina2, and audio models like Ace Step 1.5 [README.md:7-74]().
- **Memory Efficiency**: Advanced training through quantization and low-VRAM strategies to fit large models on consumer GPUs [README.md:3]().
- **Flexible Adaptation**: Multiple adaptation methods including LoRA, DoRA, LoKr, and LoRM.
- **Unified Data Pipeline**: Comprehensive handling of images, videos, and audio with latent caching and resolution bucketing [config/examples/train_lora_flux_24gb.yaml:38-39]().
- **Web UI & CLI**: Integrated dashboard for job management and a robust CLI for automation [README.md:3](), [run.py:74-151]().

**Repository:** https://github.com/ostris/ai-toolkit

This page provides a high-level architectural overview of the entire toolkit. For detailed information about specific subsystems, see the child pages:
- [Architecture Overview](#1.1)
- [Installation and Setup](#1.2)
- [Entry Points and Usage Modes](#1.3)

**Sources:** [README.md:1-74](), [run.py:74-151]()

---

## System Architecture

The AI Toolkit is organized into interconnected layers that enable flexible, memory-efficient training workflows.

### High-Level Architecture

**System Component Flow**

```mermaid
graph TB
    subgraph Entry["Entry Points"]
        CLI["run.py"]
        UI["Web UI / Manager"]
    end
    
    subgraph Config["Configuration System"]
        YAML["YAML/JSON Configs"]
        GetConfig["toolkit/config.py:get_config"]
    end
    
    subgraph Jobs["Job System"]
        GetJob["toolkit/job.py:get_job"]
        TrainJob["jobs/TrainJob.py:TrainJob"]
    end
    subgraph Processes["Process Layer"]
        ProcessDict["jobs/TrainJob.py:process_dict"]
        BaseProcess["jobs/process/BaseProcess.py:BaseProcess"]
    end
    
    CLI --> YAML
    UI --> YAML
    YAML --> GetConfig
    GetConfig --> GetJob
    GetJob --> TrainJob
    TrainJob --> ProcessDict
    ProcessDict --> BaseProcess
```

**Sources:** [run.py:74-151](), [toolkit/job.py:6-36](), [jobs/TrainJob.py:12-36](), [toolkit/config.py:68-110](), [jobs/process/BaseProcess.py:8-27]()

---

## Execution Flow

### From Configuration to Training

**Configuration to Execution Pipeline**

```mermaid
graph LR
    subgraph Input["User Input"]
        YAMLFile["config_file"]
        CLIArgs["run.py:main()"]
    end
    
    subgraph Factory["Job Factory"]
        GetJob["toolkit/job.py:get_job"]
        JobInstance["jobs/TrainJob.py:TrainJob"]
    end
    
    subgraph Execute["Process Execution"]
        Run["job.run()"]
        LoadProc["job.load_processes()"]
        ProcRun["process.run()"]
    end
    
    YAMLFile --> GetJob
    CLIArgs --> GetJob
    GetJob --> JobInstance
    JobInstance --> Run
    Run --> LoadProc
    LoadProc --> ProcRun
```

The execution flow begins when `run.py` parses arguments and iterates through the provided configuration files [run.py:74-121]():

1. **Job Initialization**: `get_job(config_file, args.name)` is called to load the configuration and instantiate the appropriate job class [run.py:123](), [toolkit/job.py:6-36]().
2. **Job Execution**: `job.run()` triggers the underlying training or processing loop [run.py:124](), [jobs/TrainJob.py:38-44]().
3. **Process Dispatch**: Jobs instantiate specific process classes defined in `process_dict` (e.g., `vae`, `slider`) to handle actual model logic [jobs/TrainJob.py:12-20]().

For details, see [Architecture Overview](#1.1) and [Entry Points and Usage Modes](#1.3).

**Sources:** [run.py:74-136](), [jobs/TrainJob.py:12-44](), [toolkit/job.py:6-36]()

---

## Core Systems

### Configuration System

The configuration system defines everything from model paths to optimizer hyperparameters using configuration loading utilities and dataclasses [toolkit/config.py:68-110]().

- **ModelConfig**: Manages architecture selection, quantization, and device settings [config/examples/train_lora_flux_24gb.yaml:64-69]().
- **TrainConfig**: Controls the training loop, including `batch_size`, `steps`, and `optimizer` [config/examples/train_lora_flux_24gb.yaml:40-63]().
- **DatasetConfig**: Configures data sources, resolutions, and augmentation options [config/examples/train_lora_flux_24gb.yaml:28-39]().

**Sources:** [toolkit/config.py:68-110](), [config/examples/train_lora_flux_24gb.yaml:28-90]()

### Job and Process System

The toolkit distinguishes between **Jobs** (the high-level task) and **Processes** (the specific implementation logic).

| Entity | Code Reference | Description |
| :--- | :--- | :--- |
| `TrainJob` | `jobs/TrainJob.py:23` | High-level job that manages the `training_folder` and loads sub-processes [jobs/TrainJob.py:23-36](). |
| `process_dict` | `jobs/TrainJob.py:12` | Dispatch table mapping config keys to specific process implementations like `TrainVAEProcess` or `TrainSliderProcess` [jobs/TrainJob.py:12-20](). |
| `BaseTrainProcess` | `jobs/process/BaseTrainProcess.py:18` | Base class for training processes, handling seeding, tensorboard logging, and config persistence [jobs/process/BaseTrainProcess.py:18-51](). |
| `BaseProcess` | `jobs/process/BaseProcess.py:8` | Base class for all processes, managing configuration access and timers [jobs/process/BaseProcess.py:8-27](). |

**Sources:** [jobs/TrainJob.py:12-44](), [jobs/process/BaseTrainProcess.py:18-51](), [jobs/process/BaseProcess.py:8-27]()

### Model Architecture Support

The toolkit supports a diverse range of architectures registered centrally [extensions_built_in/diffusion_models/__init__.py:26-66]().

**Key Supported Families:**
- **Flux Family**: FLUX.1-dev, FLUX.2, Flux.2-klein (4B/9B) [README.md:10-13]().
- **Video Family**: Wan 2.1/2.2 (1.3B, 5B, 14B), LTX-2 [README.md:53-64]().
- **Specialized**: Ace Step 1.5 (Audio), Qwen-Image (Multimodal) [README.md:18-20](), [README.md:68-70]().

**Sources:** [README.md:7-74](), [extensions_built_in/diffusion_models/__init__.py:26-66]()

---

## Entry Points

### Command-Line Interface (CLI)

The CLI is the standard way to run the toolkit. It supports sequential job execution, log redirection, and recovery modes [run.py:74-110]().

```bash
# Run a training job from a YAML config
python run.py config/my_lora_training.yaml
```

For details, see [Entry Points and Usage Modes](#1.3).

**Sources:** [run.py:74-151]()

### AI Toolkit Manager

The manager is the recommended tool for installation, updates, and launching the UI, handling environment setup and hardware detection [README.md:78-90]().

```bash
python3 -m manager launch    # start the UI
```

For details, see [Installation and Setup](#1.2).

**Sources:** [README.md:78-90]()

---

## Installation and Setup

The toolkit requires Python and an NVIDIA GPU [README.md:78-97]().

- **Manager Setup**: Automatically sets up PyTorch, Node.js, and FFmpeg locally inside the repository [README.md:78-90]().
- **Manual Setup**: Involves cloning the repository and installing dependencies [README.md:95-101](), [requirements.txt:1-2]().

For details, see [Installation and Setup](#1.2).

**Sources:** [README.md:78-101](), [requirements.txt:1-2]()

---

