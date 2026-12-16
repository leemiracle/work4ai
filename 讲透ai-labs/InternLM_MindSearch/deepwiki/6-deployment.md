<!-- source: DeepWiki mcp.deepwiki.com · repo InternLM/MindSearch · page 6 Deployment · fetched 2026-11-19 -->

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docker/msdl/templates/backend/cloud_llm.dockerfile](docker/msdl/templates/backend/cloud_llm.dockerfile)
- [docker/msdl/templates/backend/local_llm.dockerfile](docker/msdl/templates/backend/local_llm.dockerfile)

</details>



This document provides detailed instructions for deploying MindSearch in various environments. It covers direct Python deployment and Docker-based deployment options, including the specialized MindSearch Docker Launcher (MSDL) tool. For information about configuration settings, see [Configuration](#2.2), and for frontend setup details, see [Frontend Interfaces](#5).

## Deployment Overview

MindSearch supports two primary deployment methods:

1. **Direct Python Deployment**: Running the system directly with Python on your local machine or server
2. **Docker Deployment**: Running the system in Docker containers, with optional use of the MindSearch Docker Launcher (MSDL) tool

```mermaid
flowchart TD
    subgraph "MindSearch Deployment Options"
        Deploy["Deployment Methods"]
        
        Deploy --> DirectPython["Direct Python Deployment"]
        Deploy --> DockerDeploy["Docker Deployment"]
        
        DirectPython --> LocalConfig["Local Configuration"]
        DirectPython --> BackendStart["Backend Server"]
        DirectPython --> FrontendStart["Frontend Interface"]
        
        DockerDeploy --> MSDL["MindSearch Docker Launcher"]
        DockerDeploy --> ManualDocker["Manual Docker Setup"]
        
        MSDL --> DockerConfig["Configuration Generation"]
        DockerConfig --> BackendContainer["Backend Container"]
        DockerConfig --> FrontendContainer["Frontend Container"]
        
        ManualDocker --> CustomDockerfile["Custom Dockerfile"]
        CustomDockerfile --> ContainerBuild["Container Build & Run"]
    end
```

Sources: [README.md:16-145]()

## Deployment Requirements

Before deploying MindSearch, ensure you have the following prerequisites installed:

| Requirement | Direct Python | Docker |
|-------------|---------------|--------|
| Python 3.11+ | Required | Not required on host |
| Git | Required | Not required on host |
| Environment variables | Required | Required |
| Docker Engine | Not required | Required |
| Node.js & npm (for React frontend) | Required | Not required on host |

Sources: [README.md:27-33](), [docker/msdl/templates/backend/cloud_llm.dockerfile:1-27](), [docker/msdl/templates/backend/local_llm.dockerfile:1-30]()

## Direct Python Deployment

### Installation

1. Clone the repository and install dependencies:

```bash
git clone https://github.com/InternLM/MindSearch
cd MindSearch
pip install -r requirements.txt
```

2. Configure environment variables:

```bash
mv .env.example .env
# Open .env and add your keys and model configurations
```

Sources: [README.md:27-42]()

### Starting the Backend

Run the FastAPI server with appropriate parameters:

```bash
python -m mindsearch.app --lang en --model_format internlm_server --search_engine DuckDuckGoSearch --asy
```

Key command-line parameters:
- `--lang`: Language of the model (`en` for English, `cn` for Chinese)
- `--model_format`: LLM format to use (e.g., `internlm_server`, `gpt4`)
- `--search_engine`: Search engine to use (e.g., `DuckDuckGoSearch`, `BingSearch`)
- `--asy`: Deploy asynchronous agents (recommended for production)

Sources: [README.md:44-66]()

### Starting the Frontend

MindSearch supports multiple frontend interfaces:

1. **React Frontend**:
```bash
# Configure backend URL
HOST="127.0.0.1"  # modify as needed
PORT=8002
sed -i -r "s/target:\s*\"\"/target: \"${HOST}:${PORT}\"/" frontend/React/vite.config.ts

# Install and start
cd frontend/React
npm install
npm start
```

2. **Gradio Frontend**:
```bash
python frontend/mindsearch_gradio.py
```

3. **Streamlit Frontend**:
```bash
streamlit run frontend/mindsearch_streamlit.py
```

4. **Terminal Interface** (for debugging):
```bash
python -m mindsearch.terminal
```

Sources: [README.md:67-144]()

## Docker Deployment

```mermaid
flowchart LR
    subgraph "Docker Deployment Architecture"
        User["User"] --> FrontendContainer["Frontend Container"]
        FrontendContainer --> BackendContainer["Backend Container"]
        
        subgraph "Backend Container Components"
            FastAPI["FastAPI Server"] --> MindSearchAgent["mindsearch.agent"]
            MindSearchAgent --> LLM["Language Model"]
            MindSearchAgent --> SearchEngine["Web Search Engine"]
            
            LLM --> LocalLLM["Local LLM Model\n(with lmdeploy)"]
            LLM --> CloudLLM["Cloud LLM API"]
        end
        
        subgraph "Frontend Container Options"
            React["React App"]
            Gradio["Gradio Interface"]
            Streamlit["Streamlit App"]
        end
    end
```

Sources: [docker/msdl/templates/backend/cloud_llm.dockerfile:1-25](), [docker/msdl/templates/backend/local_llm.dockerfile:1-30]()

### Backend Container Types

MindSearch offers two types of backend containers:

1. **Cloud LLM Container**: 
   - Lightweight container based on Python 3.11.9
   - Uses cloud-based language models via API
   - Smaller image size, less resource-intensive
   - Dockerfile path: `docker/msdl/templates/backend/cloud_llm.dockerfile`

2. **Local LLM Container**:
   - Based on `openmmlab/lmdeploy:latest-cu12` (CUDA 12.x support)
   - Runs language models locally using lmdeploy
   - Requires GPU with appropriate CUDA support
   - Dockerfile path: `docker/msdl/templates/backend/local_llm.dockerfile`

Both containers include the necessary dependencies:
- FastAPI for backend server
- Web search libraries (duckduckgo_search)
- Lagent (v0.5.0rc1) for agent functionality
- Various utilities (pyvis, SSE support, etc.)

Sources: [docker/msdl/templates/backend/cloud_llm.dockerfile:1-25](), [docker/msdl/templates/backend/local_llm.dockerfile:1-30]()

### Manual Docker Setup

To manually build and run MindSearch with Docker:

1. Choose the appropriate Dockerfile based on your deployment needs:
   - Use `cloud_llm.dockerfile` for cloud-based language models
   - Use `local_llm.dockerfile` for local language models

2. Build the Docker image:
```bash
# For cloud LLM
docker build -f docker/msdl/templates/backend/cloud_llm.dockerfile -t mindsearch-cloud-backend .

# For local LLM
docker build -f docker/msdl/templates/backend/local_llm.dockerfile -t mindsearch-local-backend .
```

3. Run the container with environment variables:
```bash
docker run -p 8002:8002 --env-file .env mindsearch-cloud-backend python -m mindsearch.app --lang en --model_format gpt4 --search_engine DuckDuckGoSearch --asy
```

Remember to:
- Mount volumes if needed for persistent data
- Configure GPU access for local LLM containers
- Set appropriate environment variables from your .env file

Sources: [docker/msdl/templates/backend/cloud_llm.dockerfile:1-25](), [docker/msdl/templates/backend/local_llm.dockerfile:1-30]()

## MindSearch Docker Launcher (MSDL)

The MindSearch Docker Launcher (MSDL) is a specialized tool that simplifies Docker deployment by:

1. Generating appropriate Docker configurations
2. Managing backend and frontend containers
3. Handling environment variables and network configuration
4. Providing a simplified interface for deployment operations

```mermaid
sequenceDiagram
    participant User
    participant MSDL as "MindSearch Docker Launcher"
    participant Docker as "Docker Engine"
    participant Backend as "Backend Container"
    participant Frontend as "Frontend Container"
    
    User->>MSDL: Configure deployment
    MSDL->>MSDL: Generate configuration files
    MSDL->>Docker: Build backend image
    MSDL->>Docker: Build frontend image
    Docker-->>MSDL: Image build complete
    MSDL->>Docker: Run backend container
    Docker-->>Backend: Initialize
    Backend-->>Docker: Running
    MSDL->>Docker: Run frontend container
    Docker-->>Frontend: Initialize
    Frontend-->>Docker: Running
    MSDL-->>User: Deployment complete
```

### MSDL Usage

To use MSDL:

1. Navigate to the MSDL directory:
```bash
cd docker/msdl
```

2. Configure your deployment options (LLM type, frontend type, etc.)

3. Run the launcher script to build and start containers

4. Access the deployed application through the configured frontend port

Sources: [docker/msdl/templates/backend/cloud_llm.dockerfile:1-25](), [docker/msdl/templates/backend/local_llm.dockerfile:1-30]()

## Deployment Considerations

### Resource Requirements

| Deployment Type | CPU | RAM | GPU | Network |
|-----------------|-----|-----|-----|---------|
| Direct Python (Cloud LLM) | 2+ cores | 4GB+ | Not required | Internet access |
| Direct Python (Local LLM) | 4+ cores | 8GB+ | CUDA-compatible | Internet access |
| Docker (Cloud LLM) | 2+ cores | 4GB+ | Not required | Internet access |
| Docker (Local LLM) | 4+ cores | 8GB+ | CUDA-compatible with Docker GPU access | Internet access |

### Security Considerations

When deploying MindSearch, consider the following security aspects:

1. **API Keys**: Store API keys securely using environment variables
2. **Network Exposure**: Limit network exposure to trusted networks
3. **Model Access**: Ensure proper access controls for language models
4. **Container Security**: Follow Docker security best practices for container deployments

### Production Readiness Checklist

- [ ] Environment variables properly configured
- [ ] Appropriate LLM and search engine selected
- [ ] Resource requirements met
- [ ] Network ports accessible
- [ ] Monitoring and logging configured
- [ ] Backup and recovery plan in place

Sources: [README.md:25-145](), [docker/msdl/templates/backend/cloud_llm.dockerfile:1-25](), [docker/msdl/templates/backend/local_llm.dockerfile:1-30]()

---

