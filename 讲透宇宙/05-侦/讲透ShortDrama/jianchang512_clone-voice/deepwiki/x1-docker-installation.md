<!-- source: DeepWiki mcp.deepwiki.com · repo jianchang512/clone-voice · extra page Docker Installation · fetched 2026-11-12 -->

# Docker Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .dockerignore
- .github/workflows/docker-image-tag-commit.yml
- docker/build@source/dockerfile
- docker/up@cpu/.models.json
- docker/up@cpu/docker-compose.yml
- docker/up@gpu/.models.json
- docker/up@gpu/docker-compose.yml

</details>



This page provides a comprehensive guide for deploying the Clone Voice system using Docker containers. Docker offers a consistent and isolated environment that simplifies deployment across different platforms. For source code installation, see [Source Code Installation](#1.1.2).

## Overview

The Clone Voice repository supports Docker deployment with both CPU and GPU acceleration options. Docker containers package all the necessary dependencies, making installation easier and more consistent across different environments.

```mermaid
flowchart TD
    subgraph "Docker Deployment Options"
        CPU["CPU Container"] --> |"For systems without GPU"| CloneVoice["Clone Voice Application"]
        GPU["GPU Container"] --> |"For CUDA-capable systems"| CloneVoice
    end
    
    CloneVoice --> |"Exposes"| WebUI["Web UI (port 9988)"]
    
    subgraph "Persistent Storage"
        Models["TTS Models"] --> |"Mounted to"| ModelVolume["/app/tts"]
        Cache["TTS Cache"] --> |"Mounted to"| CacheVolume["/app/tts_cache"]
    end
    
    CloneVoice --> |"Uses"| Models
    CloneVoice --> |"Stores temporary files in"| Cache
```

Sources: [docker/up@gpu/docker-compose.yml](), [docker/up@cpu/docker-compose.yml](), [docker/build@source/dockerfile]()

## Prerequisites

Before proceeding with Docker installation, ensure you have the following prerequisites installed:

1. **Docker**: Install Docker from the [official Docker website](https://www.docker.com/get-started).
2. **Docker Compose**: Typically included with Docker Desktop for Windows and Mac; may need to be installed separately on Linux.
3. **NVIDIA Docker (GPU only)**: For GPU acceleration, install the NVIDIA Container Toolkit by following the [NVIDIA documentation](https://docs.nvidia.com/datacenter/cloud-native/container-toolkit/install-guide.html).

## Docker Deployment Methods

There are two primary methods to deploy Clone Voice with Docker:

1. **Using pre-built images**: Pull the official image from Docker Hub
2. **Building from source**: Build a custom Docker image using the provided Dockerfile

The diagram below illustrates these deployment methods:

```mermaid
flowchart TD
    start["Start Docker Deployment"] --> choice{"Choose Deployment Method"}
    
    choice --> |"Pre-built Image"| pull["Pull Image from Docker Hub"]
    choice --> |"Build from Source"| build["Build Custom Image"]
    
    pull --> compose["Run Docker Compose"]
    build --> |"After build"| compose
    
    compose --> cpugpu{"Choose CPU or GPU"}
    
    cpugpu --> |"CPU"| cpu["Run CPU Configuration"]
    cpugpu --> |"GPU"| gpu["Run GPU Configuration"]
    
    cpu --> running["Clone Voice Running"]
    gpu --> running
    
    running --> webui["Access Web UI at http://localhost:9988"]
```

Sources: [docker/build@source/dockerfile](), [.github/workflows/docker-image-tag-commit.yml]()

## Using Pre-built Docker Images

The easiest way to deploy Clone Voice is to use the pre-built Docker images.

### CPU Deployment

1. Create a directory for your project:
```bash
mkdir clone-voice-docker
cd clone-voice-docker
```

2. Create a file named `docker-compose.yml` with the following content:
```yaml
services:
  clone-voice:
    image: jianchang512/clone-voice:main
    container_name: clone-voice
    environment:
      - DEVICE=CPU
      - LANG=en
      - PYTHONUNBUFFERED=1
    ports:
      - "9988:9988"
    volumes:
      - ./tts:/app/tts
      - ./tts_cache:/app/tts_cache
```

3. Start the container:
```bash
docker-compose up -d
```

4. Access the web interface at `http://localhost:9988`

Sources: [docker/up@cpu/docker-compose.yml]()

### GPU Deployment

For systems with NVIDIA GPUs and the NVIDIA Container Toolkit installed:

1. Create a directory for your project:
```bash
mkdir clone-voice-docker
cd clone-voice-docker
```

2. Create a file named `docker-compose.yml` with the following content:
```yaml
services:
  clone-voice:
    image: jianchang512/clone-voice:main
    container_name: clone-voice
    environment:
      - DEVICE=CUDA
      - LANG=en
      - PYTHONUNBUFFERED=1
    ports:
      - "9988:9988"
    volumes:
      - ./tts:/app/tts
      - ./tts_cache:/app/tts_cache
    deploy:
      resources:
        reservations:
          devices:
            - driver: nvidia
              capabilities: [ gpu ]
```

3. Start the container:
```bash
docker-compose up -d
```

4. Access the web interface at `http://localhost:9988`

Sources: [docker/up@gpu/docker-compose.yml]()

## Model Setup

When you first start the container, the required models may not be present. The system will automatically download the models when needed, but this can take time depending on your internet connection. You can also manually download the models and place them in the appropriate directories.

### Understanding Volume Mapping

The Docker Compose configurations map two important volumes:

```mermaid
flowchart LR
    subgraph "Host Machine"
        HostTTS["./tts/"]
        HostCache["./tts_cache/"]
    end
    
    subgraph "Docker Container"
        ContainerTTS["/app/tts/"]
        ContainerCache["/app/tts_cache/"]
    end
    
    HostTTS -->|"Volume Mount"| ContainerTTS
    HostCache -->|"Volume Mount"| ContainerCache
    
    subgraph "Container Directories Purpose"
        ContainerTTS -->|"Contains"| Models["XTTS Models"]
        ContainerCache -->|"Contains"| Cache["Processing Cache"]
    end
```

Sources: [docker/build@source/dockerfile](), [docker/up@gpu/docker-compose.yml]()

### Manual Model Setup

If you want to manually set up the models:

1. Download the XTTS v2 model files from the Coqui.ai repository
2. Create a directory structure in your `./tts` folder:
   ```
   tts/
   └── tts_models--multilingual--multi-dataset--xtts_v2/
       ├── model.pth
       ├── config.json
       ├── vocab.json
       └── hash.md5
   ```

3. For speech-to-speech conversion, also set up:
   ```
   tts/
   └── voice_conversion_models--multilingual--vctk--freevc24/
       └── (model files)
   └── wavlm/
       └── (wavlm files)
   ```

4. Ensure the `.models.json` file is correctly set up for model configuration

Sources: [docker/up@gpu/.models.json](), [docker/up@cpu/.models.json]()

## Building a Custom Docker Image

If you want to customize the Docker image or build from source:

1. Clone the repository:
```bash
git clone https://github.com/jianchang512/clone-voice.git
cd clone-voice
```

2. Build the Docker image:
```bash
docker build -t clone-voice:custom -f docker/build@source/dockerfile .
```

3. Create a docker-compose.yml file based on the CPU or GPU examples above, but use your custom image:
```yaml
services:
  clone-voice:
    image: clone-voice:custom
    # ... rest of the configuration
```

4. Start the container:
```bash
docker-compose up -d
```

Sources: [docker/build@source/dockerfile](), [.github/workflows/docker-image-tag-commit.yml]()

## Configuration Options

You can customize the Clone Voice container through environment variables:

| Environment Variable | Description | Default | Options |
|----------------------|-------------|---------|---------|
| `DEVICE` | Processing device | `CPU` | `CPU`, `CUDA` |
| `LANG` | Interface language | `en` | `en`, `zh`, etc. |
| `WEB_ADDRESS` | Web server address | `0.0.0.0:9988` | Any valid host:port |
| `ENABLE_STS` | Enable speech-to-speech | `1` | `0` (disabled), `1` (enabled) |
| `PYTHONUNBUFFERED` | Python output buffering | `1` | `0` (buffered), `1` (unbuffered) |

To set these variables, add them to the `environment` section in your `docker-compose.yml` file.

Sources: [docker/build@source/dockerfile](), [docker/up@gpu/docker-compose.yml](), [docker/up@cpu/docker-compose.yml]()

## Docker Container Architecture

The following diagram illustrates the internal architecture of the Clone Voice Docker container:

```mermaid
flowchart TD
    subgraph "Clone Voice Docker Container"
        App["app.py"] --> |"Initializes"| Flask["Flask Web Server"]
        Flask --> |"Serves"| WebUI["Web Interface"]
        Flask --> |"Uses"| TTS["TTS System"]
        Flask --> |"Uses"| STS["Speech-to-Speech System"]
        
        TTS --> |"Uses"| XTTS["XTTS v2 Model"]
        STS --> |"Uses"| XTTS
        
        subgraph "Environment Variables"
            DEVICE["DEVICE (CPU/CUDA)"]
            LANG["LANG (Interface Language)"]
            WEB_ADDRESS["WEB_ADDRESS"]
        end
        
        DEVICE --> |"Configures"| XTTS
        LANG --> |"Configures"| WebUI
        WEB_ADDRESS --> |"Configures"| Flask
    end
    
    subgraph "Mounted Volumes"
        TTSVolume["/app/tts/"] --> |"Provides"| Models["TTS Models"]
        CacheVolume["/app/tts_cache/"] --> |"Stores"| ProcessingCache["Processing Cache"]
    end
    
    Models --> XTTS
    XTTS --> ProcessingCache
```

Sources: [docker/build@source/dockerfile](), [docker/up@gpu/docker-compose.yml](), [docker/up@cpu/docker-compose.yml]()

## Troubleshooting

### Common Issues

1. **Container fails to start with GPU configuration**:
   - Check that you have the NVIDIA Container Toolkit installed
   - Verify your GPU is CUDA-capable and drivers are up-to-date
   - Try switching to CPU mode by setting `DEVICE=CPU`

2. **Models not loading**:
   - Check that the volume mapping is correct
   - Verify model files are in the correct directory structure
   - Check the container logs for download errors

3. **Web UI not accessible**:
   - Verify the container is running with `docker ps`
   - Check port mapping is correct (9988:9988)
   - Ensure no firewall is blocking the port

### Viewing Container Logs

To view the logs from the running container:

```bash
docker logs clone-voice
```

For continuous monitoring:

```bash
docker logs -f clone-voice
```

## Advanced: Custom Model Configuration

The `.models.json` file in the Docker setup configures the available TTS models. This file is mounted into the container and provides the configuration for the Coqui TTS library to locate and use models.

If you want to use custom models or modify the model configuration:

1. Create a custom `.models.json` file based on the examples in the repository
2. Mount it in your docker-compose.yml:

```yaml
services:
  clone-voice:
    # ... other configuration
    volumes:
      # ... other volumes
      - ./.models.json:/opt/conda/lib/python3.10/site-packages/TTS/.models.json
```

This will override the default model configuration with your custom one.

Sources: [docker/up@gpu/.models.json](), [docker/up@cpu/.models.json]()

## Conclusion

Docker deployment provides a clean, isolated environment for running the Clone Voice system, making it easy to get started without complex setup procedures. With support for both CPU and GPU acceleration, you can choose the configuration that best fits your hardware.

For more information on using the system after installation, refer to the [Usage Guide](#3) section.

---

