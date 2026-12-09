<!-- source: DeepWiki mcp.deepwiki.com · repo riffusion/riffusion-hobby · page 4 Deployment Options · fetched 2026-12-09 -->

# Deployment Options

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [integrations/README.md](integrations/README.md)
- [integrations/__init__.py](integrations/__init__.py)

</details>



## Purpose and Scope

This document outlines the various ways to deploy and run the Riffusion system, including both local deployment options and cloud-based integrations. It covers running the Flask API server, using the Streamlit playground for interactive exploration, and deploying with cloud platforms such as Baseten and Replicate.

For information about system architecture, see [System Architecture](#1.2). For details on core components, see [Core Components](#2).

## Deployment Overview

Riffusion offers multiple deployment options depending on your needs, from local development environments to scalable cloud deployments.

### Deployment Options Architecture

```mermaid
graph TD
    User["User"] --> LocalDeploy
    User --> CloudDeploy
    
    subgraph "LocalDeploy[Local Deployment]"
        FlaskServer["riffusion.server"]
        StreamlitApp["riffusion.streamlit.playground"]
    end
    
    subgraph "CloudDeploy[Cloud Deployment]"
        BasetenIntegration["integrations.baseten"]
        ReplicateIntegration["integrations.cog_riffusion"]
    end
    
    FlaskServer --> RiffusionCore
    StreamlitApp --> RiffusionCore
    BasetenIntegration --> FlaskServer
    ReplicateIntegration --> RiffusionCore
    
    subgraph "RiffusionCore[Riffusion Core]"
        Pipeline["RiffusionPipeline"]
        Converter["SpectrogramImageConverter"]
    end
```

Sources: [README.md:136-151](), [integrations/README.md:1-27]()

## Local Deployment Options

### Flask API Server

The Flask API server provides Riffusion's capabilities as a REST API, making it suitable for integration with other applications or building custom frontends.

#### Running the Server

To run the Flask server locally:

```bash
python -m riffusion.server --host 127.0.0.1 --port 3013
```

Configuration parameters:
- `--host`: The host address to bind to
- `--port`: The port to listen on
- `--checkpoint`: Optional custom checkpoint directory or HuggingFace ID
- `--device`: Torch device to use (e.g., "cuda", "cpu", "mps")

Once running, the server provides an inference endpoint at `/run_inference` accessible via HTTP POST.

#### Flask Server Architecture

```mermaid
graph TD
    Client["Client Application"] -->|"HTTP POST"| FlaskServer["riffusion.server"]
    
    subgraph "FlaskServer"
        RunInferenceEndpoint["/run_inference Endpoint"]
        ModelInference["run_inference()"]
    end
    
    RunInferenceEndpoint --> ModelInference
    ModelInference --> RiffusionPipeline["RiffusionPipeline"]
    
    RiffusionPipeline -->|"Generate"| SpectrogramImage["Spectrogram Image"]
    SpectrogramImage -->|"Convert"| AudioOutput["Audio Output"]
    
    RunInferenceEndpoint -->|"InferenceOutput JSON"| Client
```

Sources: [README.md:136-173]()

#### API Usage

The server accepts POST requests with a JSON payload containing inference parameters:

| Parameter | Type | Description |
|-----------|------|-------------|
| `alpha` | float | Interpolation factor between start and end prompts |
| `num_inference_steps` | int | Number of diffusion steps |
| `seed_image_id` | string | ID of seed image to use |
| `start.prompt` | string | Text prompt for the start position |
| `start.seed` | int | Random seed for start position |
| `start.denoising` | float | Denoising strength for start position |
| `start.guidance` | float | Guidance scale for start position |
| `end.prompt` | string | Text prompt for the end position |
| `end.seed` | int | Random seed for end position |
| `end.denoising` | float | Denoising strength for end position |
| `end.guidance` | float | Guidance scale for end position |

The server returns a JSON response with base64-encoded image and audio.

Sources: [README.md:153-181]()

### Streamlit Playground

The Streamlit app provides an interactive web interface for exploring Riffusion's capabilities without requiring programming knowledge.

#### Running the Streamlit App

To launch the Streamlit playground:

```bash
python -m riffusion.streamlit.playground
```

Then access the web interface at http://127.0.0.1:8501/

#### Streamlit App Architecture

```mermaid
graph TD
    User["User"] -->|"Web Browser"| StreamlitApp["riffusion.streamlit.playground"]
    
    subgraph "StreamlitApp"
        TextToAudioPage["Text to Audio Page"]
        AudioToAudioPage["Audio to Audio Page"]
        InterpolationPage["Interpolation Demo"]
        SplitAudioPage["Split Audio Page"]
    end
    
    TextToAudioPage --> RiffusionPipeline["RiffusionPipeline"]
    AudioToAudioPage --> RiffusionPipeline
    InterpolationPage --> RiffusionPipeline
    
    RiffusionPipeline --> SpectrogramConverter["SpectrogramImageConverter"]
    SpectrogramConverter --> AudioOutput["Audio Output"]
    
    AudioOutput --> User
```

Sources: [README.md:123-134]()

## Cloud Deployment Options

### Baseten Integration

[Baseten](https://baseten.com) is a platform for building and deploying machine learning models. The Riffusion integration with Baseten wraps the Flask API server, making it accessible through Baseten's infrastructure for scalable API access.

#### Baseten Deployment Architecture

```mermaid
graph TD
    User["User"] -->|"API Request"| BasetenPlatform["Baseten Platform"]
    
    BasetenPlatform -->|"Hosts"| BasetenIntegration["integrations.baseten"]
    
    BasetenIntegration --> FlaskServer["riffusion.server"]
    
    FlaskServer --> RiffusionPipeline["RiffusionPipeline"]
    RiffusionPipeline -->|"Returns"| User
```

Sources: [integrations/README.md:5-7]()

### Replicate/Cog Integration

[Replicate](https://replicate.com) allows for easy sharing and deployment of ML models. Riffusion can be packaged using [Cog](https://github.com/replicate/cog) and deployed on Replicate.

#### Setting up Replicate/Cog

1. Install Cog and download model weights:
   ```bash
   cog run python -m integrations.cog_riffusion --download_weights
   ```

2. Run predictions locally:
   ```bash
   cog predict -i prompt_a="funky synth solo"
   ```

3. For model owners, push an updated version to Replicate:
   ```bash
   cog login
   cog push r8.im/riffusion/riffusion
   ```

The Riffusion model is available on Replicate at https://replicate.com/riffusion/riffusion.

#### Replicate Deployment Architecture

```mermaid
graph TD
    User["User"] --> ReplicatePlatform["Replicate Platform"]
    
    ReplicatePlatform -->|"Hosts"| CogModel["integrations.cog_riffusion"]
    
    CogModel --> RiffusionPipeline["RiffusionPipeline"]
    
    RiffusionPipeline -->|"Generates"| SpectrogramImage["Spectrogram Image"]
    SpectrogramImage -->|"Converts to"| AudioOutput["Audio Output"]
    
    AudioOutput -->|"Returns to"| User
```

Sources: [integrations/README.md:9-27]()

## Deployment Options Comparison

| Deployment Option | Implementation | Setup | Scalability | Use Case |
|-------------------|----------------|-------|-------------|----------|
| Flask API Server | `riffusion.server` | Local setup with Python | Limited by local hardware | Development, integration with existing apps |
| Streamlit Playground | `riffusion.streamlit.playground` | Local setup with Python | Limited by local hardware | Interactive exploration, experimentation |
| Baseten | `integrations.baseten` | Deployed via Baseten platform | High (managed service) | Production deployment, scalable API access |
| Replicate/Cog | `integrations.cog_riffusion` | Packaged with Cog, deployed to Replicate | High (managed service) | Public sharing, on-demand access |

Sources: [README.md:136-151](), [integrations/README.md:1-27]()

## Hardware Requirements

All deployment options require appropriate hardware for running the stable diffusion model:

- For real-time audio generation (producing audio in under 5 seconds), a GPU that can run the model with approximately 50 steps is needed, such as an NVIDIA 3090 or A10G.
- CPUs are supported but significantly slower
- Apple Silicon (MPS backend) is supported but some operations fall back to CPU

Sources: [README.md:68-102]()

---

