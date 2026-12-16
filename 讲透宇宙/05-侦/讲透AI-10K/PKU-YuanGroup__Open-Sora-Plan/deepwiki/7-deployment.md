<!-- source: DeepWiki mcp.deepwiki.com · repo PKU-YuanGroup/Open-Sora-Plan · page 7 Deployment · fetched 2026-11-19 -->

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docker/LICENSE](docker/LICENSE)
- [docker/README.md](docker/README.md)
- [docker/build_docker.png](docker/build_docker.png)
- [docker/docker_build.sh](docker/docker_build.sh)
- [docker/docker_run.sh](docker/docker_run.sh)
- [docker/dockerfile.base](docker/dockerfile.base)
- [docker/packages.txt](docker/packages.txt)
- [docker/ports.txt](docker/ports.txt)
- [docker/postinstallscript.sh](docker/postinstallscript.sh)
- [docker/requirements.txt](docker/requirements.txt)
- [docker/run_docker.png](docker/run_docker.png)
- [docker/setup_env.sh](docker/setup_env.sh)
- [opensora/serve/gradio_utils.py](opensora/serve/gradio_utils.py)
- [opensora/serve/gradio_web_server.py](opensora/serve/gradio_web_server.py)

</details>



This document describes the options for deploying and using the Open-Sora-Plan models. It covers two primary deployment methods: the Gradio web interface for interactive video generation, and the Docker environment for containerized deployment. For information about the inference system and generation processes themselves, see [Inference System](#6).

## Overview of Deployment Options

Open-Sora-Plan supports two main deployment approaches, each suitable for different use cases:

```mermaid
flowchart TD
    subgraph "Deployment Options"
        GradioWeb["Gradio Web Interface"]
        DockerEnv["Docker Environment"]
    end
    
    subgraph "Model Components"
        diffModel["OpenSoraDiffusionModel"]
        vaeModel["WFVAEModel"]
        promptRefiner["OpenSoraCaptionRefiner"]
        videoEnhancer["VEnhancer"]
    end
    
    subgraph "User Interaction"
        webBrowser["Web Browser"]
        commandLine["Command Line"]
    end
    
    GradioWeb --> diffModel
    GradioWeb --> vaeModel
    GradioWeb --> promptRefiner
    GradioWeb --> videoEnhancer
    
    DockerEnv --> GradioWeb
    DockerEnv --> commandLine
    
    webBrowser --> GradioWeb
    commandLine --> DockerEnv
```

Sources: 
- [opensora/serve/gradio_web_server.py](opensora/serve/gradio_web_server.py)
- [docker/README.md](docker/README.md)

## Gradio Web Interface

The Gradio web interface provides an interactive way to generate videos from text prompts. It allows users to configure generation parameters through a user-friendly UI.

### Architecture

```mermaid
flowchart TD
    subgraph "Gradio Web Interface"
        UI["Web UI Components"]
        GenFunction["generate() Function"]
        ArgParser["Command Line Arguments"]
        Pipeline["Pipeline Preparation"]
    end
    
    subgraph "Model Initialization"
        PrepPipeline["prepare_pipeline()"]
        CaptionRef["OpenSoraCaptionRefiner"]
        VidEnhance["VEnhancer (optional)"]
    end
    
    subgraph "Generation Process"
        TextPrompt["Text Prompt Processing"]
        DiffusionRun["Pipeline Execution"]
        VideoSave["Video Saving"]
    end
    
    User["User"] --> UI
    UI --> GenFunction
    ArgParser --> Pipeline
    Pipeline --> PrepPipeline
    ArgParser --> CaptionRef
    ArgParser --> VidEnhance
    
    GenFunction --> TextPrompt
    TextPrompt --> CaptionRef
    TextPrompt --> DiffusionRun
    DiffusionRun --> VidEnhance
    DiffusionRun --> VideoSave
    VideoSave --> UI
```

Sources:
- [opensora/serve/gradio_web_server.py:21-152](opensora/serve/gradio_web_server.py)
- [opensora/serve/gradio_utils.py:10-17](opensora/serve/gradio_utils.py)

### Setup and Configuration

To launch the Gradio web server, you need to run the `gradio_web_server.py` script with appropriate arguments. Below are the key configuration parameters:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `--model_path` | Path to the pre-trained model | `LanguageBind/Open-Sora-Plan-v1.0.0` |
| `--version` | Model version | `v1_3` |
| `--caption_refiner` | Path to the caption refiner model | `None` |
| `--ae` | VAE model type | `CausalVAEModel_4x8x8` |
| `--ae_path` | Path to the VAE model | `CausalVAEModel_4x8x8` |
| `--enhance_video` | Path to video enhancement model | `None` |
| `--enable_tiling` | Enable tiling for large resolutions | `False` |
| `--save_memory` | Enable memory optimization | `False` |
| `--gradio_port` | Port for the Gradio server | `11900` |
| `--fps` | Frames per second for output videos | `18` |

Sources:
- [opensora/serve/gradio_web_server.py:156-177](opensora/serve/gradio_web_server.py)

### Running the Web Interface

To start the Gradio web server with default settings:

```bash
python opensora/serve/gradio_web_server.py
```

For a more customized setup:

```bash
python opensora/serve/gradio_web_server.py \
    --model_path /path/to/model \
    --version v1_3 \
    --caption_refiner /path/to/refiner \
    --gradio_port 12000 \
    --fps 24 \
    --enable_tiling
```

The web interface will be accessible at `http://localhost:<gradio_port>`, where you can:

1. Enter a text prompt
2. Adjust generation parameters (frames, samples, guidance scale, steps)
3. Click "Run" to generate videos
4. View the generated video in the result panel

Sources:
- [opensora/serve/gradio_web_server.py:302-306](opensora/serve/gradio_web_server.py)
- [opensora/serve/gradio_web_server.py:202-297](opensora/serve/gradio_web_server.py)

### User Interface Components

The Gradio interface comprises several input components for controlling generation:

```mermaid
flowchart TD
    subgraph "Gradio Web Interface"
        Logo["Logo & Title"]
        InputSection["Input Section"]
        ResultSection["Result Section"]
        ExamplesSection["Examples Section"]
    end
    
    subgraph "Input Controls"
        Prompt["Text Prompt Input"]
        Seeds["Seed & Randomize"]
        Frames["Number of Frames"]
        Samples["Number of Samples"]
        Guidance["Guidance Scale"]
        Steps["Inference Steps"]
        RunButton["Run Button"]
    end
    
    InputSection --> Prompt
    InputSection --> Seeds
    InputSection --> Frames
    InputSection --> Samples
    InputSection --> Guidance
    InputSection --> Steps
    InputSection --> RunButton
    
    RunButton --> Generate["generate() Function"]
    Generate --> ResultSection["Video Result Display"]
    ExamplesSection --> Prompt
```

Sources:
- [opensora/serve/gradio_web_server.py:202-277](opensora/serve/gradio_web_server.py)
- [opensora/serve/gradio_utils.py:28-43](opensora/serve/gradio_utils.py)

## Docker Environment

The Docker environment provides a containerized solution for both development and deployment. It includes all necessary dependencies and can be used to run the Gradio web interface or for command-line inference.

### Docker Architecture

```mermaid
flowchart TD
    subgraph "Docker Environment"
        Base["Base Image (NVIDIA PyTorch)"]
        Dependencies["Python & System Dependencies"]
        WorkDir["Workspace Mount"]
        Ports["Exposed Ports"]
    end
    
    subgraph "Build Process"
        DockerBuild["docker_build.sh"]
        BuildArgs["Build Arguments"]
        Dockerfile["dockerfile.base"]
    end
    
    subgraph "Run Process"
        DockerRun["docker_run.sh"]
        GPUAccess["GPU Access"]
        VolumeMounts["Volume Mounts"]
        PortExpose["Port Exposure"]
    end
    
    subgraph "Configuration Files"
        SetupEnv["setup_env.sh"]
        Requirements["requirements.txt"]
        Packages["packages.txt"]
        PortsFile["ports.txt"]
    end
    
    DockerBuild --> Dockerfile
    BuildArgs --> DockerBuild
    SetupEnv --> BuildArgs
    Requirements --> Dockerfile
    Packages --> Dockerfile
    
    DockerRun --> GPUAccess
    DockerRun --> VolumeMounts
    DockerRun --> PortExpose
    PortsFile --> PortExpose
    SetupEnv --> DockerRun
    
    Base --> Dockerfile
    Dockerfile --> Dependencies
    Dependencies --> WorkDir
    Ports --> DockerRun
```

Sources:
- [docker/dockerfile.base](docker/dockerfile.base)
- [docker/docker_build.sh](docker/docker_build.sh)
- [docker/docker_run.sh](docker/docker_run.sh)
- [docker/setup_env.sh](docker/setup_env.sh)

### Building the Docker Image

To build the Docker image for Open-Sora-Plan:

1. Navigate to the docker directory
2. Run the build script:

```bash
cd docker
./docker_build.sh
```

The build script uses the following key files:

- `setup_env.sh`: Defines environment variables like image tag and base image
- `dockerfile.base`: The main Dockerfile that sets up the environment
- `requirements.txt`: Lists Python dependencies
- `packages.txt`: Lists system packages to install

You can customize the Docker image by modifying:

- The `TAG` variable in `setup_env.sh` (default: `open_sora_plan:dev`)
- The `BASE_TAG` variable (default: `nvcr.io/nvidia/pytorch:23.05-py3`)
- Python dependencies in `requirements.txt`
- System packages in `packages.txt`

Sources:
- [docker/docker_build.sh](docker/docker_build.sh)
- [docker/setup_env.sh](docker/setup_env.sh)
- [docker/requirements.txt](docker/requirements.txt)
- [docker/packages.txt](docker/packages.txt)

### Running the Docker Container

To run the Docker container:

```bash
cd docker
./docker_run.sh
```

This script:

1. Checks if a container with the specified image is already running
2. If not, starts a new container with:
   - GPU access enabled (`--gpus all`)
   - The current directory mounted to `/home/developer/workspace`
   - Ports exposed as defined in `ports.txt`
3. Connects to the container's shell

Once inside the container, you can run the Gradio web server:

```bash
cd /path/to/open-sora-plan
python opensora/serve/gradio_web_server.py
```

Sources:
- [docker/docker_run.sh](docker/docker_run.sh)
- [docker/ports.txt](docker/ports.txt)

### Docker Configuration Options

The Docker environment can be customized through several configuration files:

| File | Purpose | Example Content |
|------|---------|-----------------|
| `setup_env.sh` | Environment variables | Docker tags, user settings |
| `requirements.txt` | Python dependencies | PyTorch, transformers, etc. |
| `packages.txt` | System packages | wget, curl, git |
| `ports.txt` | Exposed ports | `-p 6006:6006` |
| `postinstallscript.sh` | Custom setup scripts | Additional installation steps |

To expose the Gradio web interface from within Docker, ensure that the Gradio port (default: 11900) is added to `ports.txt`:

```
-p 11900:11900
```

Sources:
- [docker/setup_env.sh](docker/setup_env.sh)
- [docker/requirements.txt](docker/requirements.txt)
- [docker/packages.txt](docker/packages.txt)
- [docker/ports.txt](docker/ports.txt)
- [docker/postinstallscript.sh](docker/postinstallscript.sh)

## Deployment Workflow Comparison

The following table compares the two deployment options:

| Feature | Gradio Web Interface | Docker Environment |
|---------|----------------------|---------------------|
| **Use Case** | Interactive video generation | Development and deployment |
| **Ease of Setup** | Simpler, requires Python environment | More complex, requires Docker |
| **Isolation** | Runs in host environment | Containerized with dependencies |
| **Portability** | Less portable | Highly portable across systems |
| **Resource Usage** | Direct GPU access | Containerized GPU access |
| **UI Access** | Web browser | Web browser (when running Gradio) |
| **Customization** | Command-line arguments | Container environment and arguments |
| **Scaling** | Single instance | Can be adapted for container orchestration |

## Troubleshooting

### Common Gradio Issues

- **Port already in use**: Change the port using `--gradio_port <port_number>`
- **CUDA out of memory**: Try enabling memory optimization with `--save_memory` or reduce the number of frames/samples
- **Model loading failures**: Verify model paths and ensure models are downloaded

### Common Docker Issues

- **GPU not available**: Ensure NVIDIA Docker runtime is installed and configured
- **Permission issues**: Check user permissions in the container configuration
- **Port mapping issues**: Verify ports are correctly exposed in `ports.txt`

Sources:
- [opensora/serve/gradio_web_server.py:156-177](opensora/serve/gradio_web_server.py)
- [docker/docker_run.sh:23-35](docker/docker_run.sh)

---

