<!-- source: DeepWiki mcp.deepwiki.com · repo MaoXiaoYuZ/Long-Novel-GPT · page 5 Deployment · fetched 2026-11-12 -->

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .env.example
- backend/app.py
- backend/healthcheck.py
- docker_run.sh
- readme.md

</details>



This document provides instructions for deploying the Long-Novel-GPT system using Docker, including configuration options, environment setup, and troubleshooting. For information about the system architecture and components, see [Architecture](#2).

## Overview

Long-Novel-GPT can be deployed using Docker, making it easy to set up and run on any system that supports Docker. The deployment uses environment variables for configuration, and the system can be configured to use various LLM providers or local LLM services.

### Deployment Architecture

```mermaid
flowchart TB
    subgraph "Docker Container"
        Frontend["Frontend Service\n(Port 80)"]
        Backend["Backend Service\n(Port 7869)"]
        HealthCheck["Health Check Service"]
    end
    
    EnvFile[".env Configuration File"]
    User["End User"]
    
    subgraph "LLM Services"
        OpenAI["OpenAI API"]
        Wenxin["Baidu Wenxin API"]
        Zhipu["ZhipuAI API"]
        Doubao["Doubao API"]
        LocalLLM["Local LLM Service"]
    end
    
    EnvFile -->|"Configuration"| Frontend
    EnvFile -->|"Configuration"| Backend
    User -->|"HTTP Requests"| Frontend
    Frontend -->|"API Calls\n(Port 7869)"| Backend
    Backend -->|"API Calls"| OpenAI & Wenxin & Zhipu & Doubao & LocalLLM
    HealthCheck -->|"Health Checks"| Backend
    
    classDef container fill:#f9f9f9,stroke:#333
    class "Docker Container" container
```

Sources: [readme.md:70-86](), [.env.example:6-16](), [backend/app.py:29-30]()

## Prerequisites

Before deploying Long-Novel-GPT, ensure you have:

1. Docker installed on your system
2. API keys for at least one LLM provider (OpenAI, Baidu Wenxin, ZhipuAI, or Doubao)
3. Sufficient disk space for the Docker image (~1GB)
4. Port 80 available (or another port that you can configure)

Sources: [readme.md:70-86]()

## Deployment Steps

### 1. Pull the Docker Image

```bash
docker pull maoxiaoyuz/long-novel-gpt:latest
```

Sources: [readme.md:74-76]()

### 2. Configure Environment Variables

1. Download the `.env.example` file from the repository or copy it from another location
2. Rename it to `.env`
3. Edit the file to configure your deployment settings, including:
   - Thread settings
   - Server configuration
   - API keys for LLM providers
   - Default models

Example of minimal required configuration:

```
# Thread Configuration
MAX_THREAD_NUM=5

# Server Configuration
FRONTEND_PORT=80
BACKEND_PORT=7869
BACKEND_HOST=0.0.0.0
WORKERS=4
THREADS=2
TIMEOUT=120

# At least one LLM provider configuration
# For example, OpenAI:
GPT_BASE_URL=https://api.openai.com/v1
GPT_API_KEY=your_openai_api_key
GPT_AVAILABLE_MODELS=gpt-4o,gpt-4o-mini

# Default Model Settings
DEFAULT_MAIN_MODEL=gpt/gpt-4o
DEFAULT_SUB_MODEL=gpt/gpt-4o-mini
```

Sources: [.env.example:1-88](), [readme.md:78-81]()

### 3. Run the Docker Container

```bash
docker run -p 80:80 --env-file .env -d maoxiaoyuz/long-novel-gpt:latest
```

If you need to change the port mapping (e.g., to use port 8080 instead of 80):

```bash
docker run -p 8080:80 --env-file .env -d maoxiaoyuz/long-novel-gpt:latest
```

Sources: [readme.md:82-84](), [docker_run.sh:6]()

### 4. Access the Application

After deploying, access the Long-Novel-GPT interface by navigating to:

- If deployed locally: `http://localhost` or `http://localhost:PORT` (if you changed the port)
- If deployed on a server: `http://SERVER_IP` or `http://SERVER_IP:PORT`

Sources: [readme.md:86]()

## Deployment Flow

```mermaid
sequenceDiagram
    participant User as "User"
    participant Docker as "Docker"
    participant Container as "Long-Novel-GPT Container"
    participant LLM as "LLM Service"
    
    User->>Docker: Pull docker image
    Docker-->>User: Image downloaded
    
    User->>User: Configure .env file
    
    User->>Docker: Run container with .env
    Docker->>Container: Start with env variables
    Container->>Container: Initialize Frontend (Port 80)
    Container->>Container: Initialize Backend (Port 7869)
    Container->>Container: Setup health check service
    
    Container-->>User: Service available
    
    User->>Container: Access web interface
    Container->>LLM: Make API calls
    LLM-->>Container: Return responses
    Container-->>User: Display results
```

Sources: [readme.md:70-86](), [backend/app.py:340](), [backend/healthcheck.py:8-21]()

## Using Local LLM Services

Long-Novel-GPT can connect to locally running LLM services (e.g., llama.cpp, text-generation-webui) by following these special steps:

1. Add the `--add-host` flag to the Docker command:

```bash
docker run -p 80:80 --env-file .env --add-host=host.docker.internal:host-gateway -d maoxiaoyuz/long-novel-gpt:latest
```

2. Configure the `.env` file to use the local service:

```
# Local Model Settings
LOCAL_BASE_URL=http://host.docker.internal:YOUR_PORT/v1
LOCAL_API_KEY=your_local_api_key
LOCAL_AVAILABLE_MODELS=your_local_model_name

# Set as default model if desired
DEFAULT_MAIN_MODEL=local/your_local_model_name
DEFAULT_SUB_MODEL=local/your_local_model_name
```

**Important**: Replace `localhost` or `127.0.0.1` with `host.docker.internal` in the `LOCAL_BASE_URL`.

Sources: [readme.md:93-110](), [.env.example:72-78]()

## Configuration Options

The `.env` file supports numerous configuration options. Here are the key sections:

### Thread Configuration

```
MAX_THREAD_NUM=5
```

Controls the maximum number of parallel threads for content generation. Higher values increase speed but also increase API costs.

### Server Configuration

```
FRONTEND_PORT=80
BACKEND_PORT=7869
BACKEND_HOST=0.0.0.0
WORKERS=4
THREADS=2
TIMEOUT=120
```

- `FRONTEND_PORT`: Port for web interface
- `BACKEND_PORT`: Port for backend API
- `BACKEND_HOST`: Host address for backend API
- `WORKERS`: Number of Gunicorn worker processes
- `THREADS`: Threads per worker process
- `TIMEOUT`: Request timeout in seconds

### MongoDB Configuration (Optional)

```
ENABLE_MONGODB=false
MONGODB_URI=mongodb://host.docker.internal:27017/
MONGODB_DB_NAME=llm_api
ENABLE_MONGODB_CACHE=true
CACHE_REPLAY_SPEED=2
CACHE_REPLAY_MAX_DELAY=5
```

Optional MongoDB integration for caching API responses.

### API Cost Limits

```
API_HOURLY_LIMIT_RMB=100
API_DAILY_LIMIT_RMB=500
API_USD_TO_RMB_RATE=7
```

Limits for API spending (requires MongoDB).

### LLM Provider Configurations

The `.env` file includes sections for configuring various LLM providers:

1. Wenxin API (Baidu)
2. Doubao API
3. GPT API (OpenAI)
4. Local Model
5. ZhipuAI API

For each provider, you need to configure:
- API keys
- Base URLs (when applicable)
- Available models

### Default Model Settings

```
DEFAULT_MAIN_MODEL=zhipuai/glm-4-air
DEFAULT_SUB_MODEL=zhipuai/glm-4-flashx
```

Specifies the default models to use for main and secondary tasks.

Sources: [.env.example:1-88]()

## Configuration Object Model

```mermaid
classDiagram
    class "EnvironmentConfiguration" {
        +ThreadConfig threadConfig
        +ServerConfig serverConfig
        +MongoDBConfig mongoDBConfig
        +APILimitConfig apiLimitConfig
        +LLMProviderConfigs llmProviders
        +DefaultModelConfig defaultModels
    }

    class "ThreadConfig" {
        +int MAX_THREAD_NUM
    }

    class "ServerConfig" {
        +int FRONTEND_PORT
        +int BACKEND_PORT
        +string BACKEND_HOST
        +int WORKERS
        +int THREADS
        +int TIMEOUT
    }

    class "MongoDBConfig" {
        +bool ENABLE_MONGODB
        +string MONGODB_URI
        +string MONGODB_DB_NAME
        +bool ENABLE_MONGODB_CACHE
        +int CACHE_REPLAY_SPEED
        +int CACHE_REPLAY_MAX_DELAY
    }

    class "APILimitConfig" {
        +int API_HOURLY_LIMIT_RMB
        +int API_DAILY_LIMIT_RMB
        +float API_USD_TO_RMB_RATE
    }

    class "LLMProviderConfigs" {
        +WenxinConfig wenxin
        +DoubaoConfig doubao
        +GPTConfig gpt
        +LocalConfig local
        +ZhipuAIConfig zhipuai
    }

    class "DefaultModelConfig" {
        +string DEFAULT_MAIN_MODEL
        +string DEFAULT_SUB_MODEL
    }

    "EnvironmentConfiguration" -- "ThreadConfig"
    "EnvironmentConfiguration" -- "ServerConfig"
    "EnvironmentConfiguration" -- "MongoDBConfig"
    "EnvironmentConfiguration" -- "APILimitConfig"
    "EnvironmentConfiguration" -- "LLMProviderConfigs"
    "EnvironmentConfiguration" -- "DefaultModelConfig"
```

Sources: [.env.example:1-88]()

## Health Checking

The Long-Novel-GPT container includes a health check system that verifies the backend service is running properly. This service periodically sends a GET request to the `/health` endpoint and checks for a 200 status response.

```mermaid
flowchart LR
    HealthCheck["healthcheck.py"] -->|"GET /health"| BackendService["Backend Service\n(app.py)"]
    BackendService -->|"200 OK\n{status: healthy, timestamp: ...}"| HealthCheck
    HealthCheck -->|"Exit Code 0\n(Success)"| Docker["Docker Health Status"]
    HealthCheck -->|"Exit Code 1\n(Failure)"| Docker
```

Sources: [backend/healthcheck.py:8-21](), [backend/app.py:34-39]()

## Troubleshooting

### Container Won't Start

1. Check if the required ports are available:
   ```bash
   netstat -tuln | grep 80
   ```

2. Verify your `.env` file is properly formatted with no syntax errors

3. Check Docker logs:
   ```bash
   docker logs [container_id]
   ```

### API Connection Issues

1. Verify your API keys in the `.env` file
2. Check network connectivity to the API providers
3. If using local LLMs, ensure you've added the `--add-host` flag and used `host.docker.internal` instead of `localhost`

### Environment Changes Not Taking Effect

If you modify the `.env` file after starting the container, you must restart the container for changes to take effect:

```bash
docker stop [container_id]
docker run -p 80:80 --env-file .env -d maoxiaoyuz/long-novel-gpt:latest
```

Sources: [readme.md:84-86]()

## Memory and Resource Requirements

The Long-Novel-GPT container requires:

- Minimum 2GB RAM
- At least 1GB disk space
- The resource usage will increase with:
  - Higher `MAX_THREAD_NUM` values
  - More concurrent users
  - Larger content generation tasks

Sources: [.env.example:1-3](), [backend/app.py:41-65]()

## System Service Integration

For running Long-Novel-GPT as a system service, you can create a systemd service unit file:

```
[Unit]
Description=Long-Novel-GPT Docker Container
After=docker.service
Requires=docker.service

[Service]
TimeoutStartSec=0
Restart=always
ExecStartPre=-/usr/bin/docker stop long-novel-gpt
ExecStartPre=-/usr/bin/docker rm long-novel-gpt
ExecStart=/usr/bin/docker run --name long-novel-gpt -p 80:80 --env-file /path/to/.env -d maoxiaoyuz/long-novel-gpt:latest

[Install]
WantedBy=multi-user.target
```

Save this file as `/etc/systemd/system/long-novel-gpt.service`, then enable and start the service:

```bash
sudo systemctl enable long-novel-gpt
sudo systemctl start long-novel-gpt
```

Sources: [readme.md:70-86]()

---

