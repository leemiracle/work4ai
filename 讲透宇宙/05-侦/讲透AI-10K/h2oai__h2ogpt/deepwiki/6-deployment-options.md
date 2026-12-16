<!-- source: DeepWiki mcp.deepwiki.com · repo h2oai/h2ogpt · page 6 Deployment Options · fetched 2026-11-19 -->

# Deployment Options

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [Makefile](Makefile)
- [ci/jenkinsfile](ci/jenkinsfile)
- [docker_build_script_ubuntu.sh](docker_build_script_ubuntu.sh)
- [docs/FAQ.md](docs/FAQ.md)
- [docs/README_CPU.md](docs/README_CPU.md)
- [docs/README_DOCKER.md](docs/README_DOCKER.md)
- [docs/README_GPU.md](docs/README_GPU.md)
- [docs/README_InferenceServers.md](docs/README_InferenceServers.md)
- [docs/setup_docker_linux.sh](docs/setup_docker_linux.sh)
- [helm/h2ogpt-chart/.helmignore](helm/h2ogpt-chart/.helmignore)
- [helm/h2ogpt-chart/Chart.yaml](helm/h2ogpt-chart/Chart.yaml)
- [helm/h2ogpt-chart/templates/_helpers.tpl](helm/h2ogpt-chart/templates/_helpers.tpl)
- [helm/h2ogpt-chart/templates/config-map.yaml](helm/h2ogpt-chart/templates/config-map.yaml)
- [helm/h2ogpt-chart/templates/deployment.yaml](helm/h2ogpt-chart/templates/deployment.yaml)
- [helm/h2ogpt-chart/templates/service.yaml](helm/h2ogpt-chart/templates/service.yaml)
- [helm/h2ogpt-chart/values.yaml](helm/h2ogpt-chart/values.yaml)
- [tests/conftest.py](tests/conftest.py)
- [tests/test_inference_servers.py](tests/test_inference_servers.py)
- [tests/test_manual_test.py](tests/test_manual_test.py)
- [version.txt](version.txt)

</details>



This page outlines the various ways to deploy h2oGPT, covering local installations, Docker deployments, Kubernetes configurations, and integrations with inference servers. For information about model-specific details, see [LLM Integration](#3), and for development setup, see [Installation](#1.1).

## Overview of Deployment Options

h2oGPT supports multiple deployment options to meet various requirements from personal use to production environments. Each approach offers different tradeoffs in terms of simplicity, scalability, and resource utilization.

### Deployment Methods Summary

| Deployment Method | Use Case | Complexity | Scalability | Resource Isolation |
|-------------------|----------|------------|-------------|-------------------|
| Local Python | Development, personal use | Low | Limited | None |
| Docker | Individual deployments, testing | Medium | Good | High |
| Kubernetes/Helm | Production environments | High | Excellent | High |
| Inference Server + Client | Distributed workloads | Medium | Excellent | High |

## Local Deployment

The simplest way to deploy h2oGPT is by running it directly on your local machine using Python. This method is ideal for development, testing, or personal use.

```mermaid
flowchart TD
    subgraph "Local Deployment"
        User["User"] --> |"python generate.py"| H2OGPT["h2oGPT Application"]
        H2OGPT --> |"Loads models locally"| Models["Local Models"]
        H2OGPT --> |"Serves UI"| UI["Gradio Web UI \n(http://localhost:7860)"]
        H2OGPT --> |"Optional API"| API["OpenAI-compatible API \n(http://localhost:5000)"]
    end
```

Basic local deployment command:

```bash
python generate.py --base_model=h2oai/h2ogpt-4096-llama2-7b-chat
```

For document Q&A functionality:

```bash
python generate.py --base_model=h2oai/h2ogpt-4096-llama2-7b-chat --langchain_mode=UserData --user_path=user_path
```

Sources: [docs/README_GPU.md:1-30](), [docs/README_CPU.md:1-45]()

## Docker Deployment

Docker provides a containerized environment that ensures consistent deployment across different systems. h2oGPT offers official Docker images that include all necessary dependencies.

### Docker Architecture

```mermaid
flowchart TD
    subgraph "Docker Deployment"
        direction LR
        User["User"] --> |"HTTP requests"| Container["Docker Container"]
        
        subgraph Container["h2oGPT Docker Container"]
            GradioServer["Gradio Server\n(port 7860)"]
            OpenAIServer["OpenAI API Server\n(port 5000)"]
            FunctionServer["Function Server\n(port 5002)"]
            AgentServer["Agent Server\n(port 5004)"]
            H2OGPT["h2oGPT Application"]
            
            H2OGPT --> GradioServer
            H2OGPT --> OpenAIServer
            H2OGPT --> FunctionServer
            H2OGPT --> AgentServer
        end
        
        Container --> |"Optional mount"| UserPath["User Documents\n(~/user_path)"]
        Container --> |"Optional mount"| HFCache["HuggingFace Cache\n(~/.cache/huggingface)"]
        Container --> |"Optional mount"| SaveDir["Save Directory\n(~/save)"]
    end
```

### Docker Setup on Linux

For Ubuntu and other Linux distributions:

1. Install Docker and NVIDIA Container Toolkit (for GPU support):
```bash
# Install Docker
sudo apt update
sudo apt install -y apt-transport-https ca-certificates curl software-properties-common
curl -fsSL https://download.docker.com/linux/ubuntu/gpg | sudo apt-key add -
sudo add-apt-repository "deb [arch=amd64] https://download.docker.com/linux/ubuntu focal stable"
sudo apt install -y docker-ce
sudo usermod -aG docker $USER

# Install NVIDIA Container Toolkit
sudo apt-get install -y nvidia-container-toolkit
sudo nvidia-ctk runtime configure --runtime=docker
sudo systemctl restart docker
```

2. Verify the installation:
```bash
sudo docker run --rm --runtime=nvidia --gpus all ubuntu nvidia-smi
```

Sources: [docs/setup_docker_linux.sh:1-63](), [docs/README_DOCKER.md:1-39]()

### Running h2oGPT with Docker

Basic Docker run command:

```bash
mkdir -p ~/.cache/huggingface/hub/ ~/save ~/user_path
docker run \
    --gpus all \
    --runtime=nvidia \
    --shm-size=2g \
    -p 7860:7860 \
    -p 5000:5000 \
    --rm --init \
    -v "${HOME}"/.cache/huggingface/hub/:/workspace/.cache/huggingface/hub \
    -v "${HOME}"/save:/workspace/save \
    -v "${HOME}"/user_path:/workspace/user_path \
    gcr.io/vorvan/h2oai/h2ogpt-runtime:0.2.1 /workspace/generate.py \
    --base_model=HuggingFaceH4/zephyr-7b-beta \
    --use_safetensors=True \
    --prompt_type=zephyr \
    --save_dir='/workspace/save/' \
    --user_path=/workspace/user_path \
    --langchain_mode="LLM" \
    --langchain_modes="['UserData', 'LLM']" \
    --score_model=None
```

For offline deployment:

```bash
export TRANSFORMERS_OFFLINE=1
export HF_HUB_OFFLINE=1
docker run --gpus all \
    --runtime=nvidia \
    --shm-size=2g \
    -e TRANSFORMERS_OFFLINE=$TRANSFORMERS_OFFLINE \
    -e HF_HUB_OFFLINE=$HF_HUB_OFFLINE \
    ... (remaining options)
```

Sources: [docs/README_DOCKER.md:89-204]()

### Building Custom Docker Images

You can build a custom Docker image if you need specific configurations:

```bash
touch build_info.txt
docker build -t h2ogpt .
```

Sources: [Dockerfile:1-47](), [docker_build_script_ubuntu.sh:1-154](), [docs/README_DOCKER.md:61-88]()

## Kubernetes Deployment with Helm

For production deployments, h2oGPT provides Helm charts for Kubernetes orchestration. This approach offers scalability, high availability, and resource management.

### Kubernetes Architecture

```mermaid
flowchart TD
    subgraph "Kubernetes Deployment"
        User["User"] -->|"Access"| IngressOrService["Ingress/Service"]
        
        IngressOrService -->|"Routes to"| H2OGPTPod["h2oGPT Pod"]
        
        subgraph "h2oGPT Pod"
            H2OGPTContainer["h2oGPT Container"]
            
            subgraph "Optional Inference Containers"
                direction LR
                VLLMContainer["vLLM Container"]
                TGIContainer["TGI Container"]
                LMDeployContainer["LMDeploy Container"]
            end
            
            H2OGPTContainer --> |"Local or Internal"| VLLMContainer
            H2OGPTContainer --> |"Local or Internal"| TGIContainer
            H2OGPTContainer --> |"Local or Internal"| LMDeployContainer
        end
        
        H2OGPTPod -->|"Uses"| PVC["Persistent Volume Claim\n(models, cache)"]
        
        subgraph "External Inference"
            direction LR
            ExternalLLM["External LLM Service"]
            OpenAIAPI["OpenAI API"]
            AzureOpenAI["Azure OpenAI"]
        end
        
        H2OGPTContainer -->|"Optional"| ExternalLLM
        H2OGPTContainer -->|"Optional"| OpenAIAPI
        H2OGPTContainer -->|"Optional"| AzureOpenAI
    end
```

### Helm Chart Configuration

The h2oGPT Helm chart supports multiple deployment configurations:

1. Standalone h2oGPT
2. h2oGPT with internal inference servers (vLLM, TGI, or LMDeploy)
3. h2oGPT with external inference endpoints

Key components in the Helm chart:

- **Deployment**: Defines the h2oGPT pod and containers
- **Services**: Exposes ports for web UI, OpenAI API, function server, and agent server
- **ConfigMap**: Contains configuration for h2oGPT and inference servers
- **PersistentVolumeClaim**: For model storage and cache

Example deployment using Helm:

```bash
helm install h2ogpt ./helm/h2ogpt-chart \
  --set h2ogpt.image.tag=0.2.1 \
  --set h2ogpt.overrideConfig.base_model=HuggingFaceH4/zephyr-7b-beta \
  --set h2ogpt.overrideConfig.prompt_type=zephyr
```

### Stack Deployment Option

The Helm chart supports a "stack" deployment option that places both h2oGPT and vLLM in the same pod:

```yaml
h2ogpt:
  enabled: true
  stack:
    enabled: true
vllm:
  enabled: true
```

Sources: [helm/h2ogpt-chart/templates/deployment.yaml:1-358](), [helm/h2ogpt-chart/values.yaml:1-296](), [helm/h2ogpt-chart/templates/service.yaml:1-98](), [helm/h2ogpt-chart/Chart.yaml:1-25]()

## Inference Server Integration

h2oGPT can be deployed as a client that connects to various inference servers, allowing for distributed architectures where LLM inference is handled by specialized servers.

### Inference Server Architecture

```mermaid
flowchart LR
    subgraph "Client-Server Deployment"
        direction TB
        User["User"] -->|"Interacts with"| H2OGPTClient["h2oGPT Client"]
        
        subgraph "Inference Options"
            direction TB
            VLLM["vLLM Server"]
            TGI["Text Generation Inference"]
            OpenAIEndpoint["OpenAI API"]
            AzureOpenAI["Azure OpenAI"]
            OLLaMa["oLLaMa Server"]
            GradioEndpoint["Gradio Inference Server"]
            Anthropic["Anthropic Claude API"]
            MistralAI["Mistral AI API"]
            GoogleAPI["Google API"]
        end
        
        H2OGPTClient -->|"inference_server parameter"| VLLM
        H2OGPTClient -->|"inference_server parameter"| TGI
        H2OGPTClient -->|"inference_server parameter"| OpenAIEndpoint
        H2OGPTClient -->|"inference_server parameter"| AzureOpenAI
        H2OGPTClient -->|"inference_server parameter"| OLLaMa
        H2OGPTClient -->|"inference_server parameter"| GradioEndpoint
        H2OGPTClient -->|"inference_server parameter"| Anthropic
        H2OGPTClient -->|"inference_server parameter"| MistralAI
        H2OGPTClient -->|"inference_server parameter"| GoogleAPI
    end
```

### Supported Inference Servers

| Server Type | Connection String Format | Example |
|-------------|------------------------|---------|
| vLLM | `vllm:host:port` | `vllm:127.0.0.1:5000` |
| vLLM Chat API | `vllm_chat:url` | `vllm_chat:https://vllm.h2o.ai:5000/v1` |
| Text Generation Inference | `http://host:port` | `http://127.0.0.1:8080` |
| OpenAI | `openai_chat` | `openai_chat` |
| Azure OpenAI | `openai_azure_chat:deployment:endpoint:None:apikey` | `openai_azure_chat:deployment:endpoint.openai.azure.com/:None:apikey` |
| Anthropic | `anthropic` | `anthropic` |
| Google | `google` | `google` |
| MistralAI | `mistralai` | `mistralai` |
| Groq | `groq` | `groq` |
| oLLaMa | `vllm_chat:http://localhost:11434/v1/` | `vllm_chat:http://localhost:11434/v1/` |
| Gradio | URL to Gradio server | `https://gradio.h2o.ai` |

Sources: [docs/FAQ.md:381-407](), [docs/README_InferenceServers.md:1-417]()

### Using Inference Servers

To run h2oGPT with an external inference server:

```bash
python generate.py --inference_server="vllm:localhost:5000" --base_model=h2oai/h2ogpt-4096-llama2-7b-chat
```

For an example with oLLaMa:

```bash
python generate.py --base_model=mistral:v0.3 --inference_server=vllm_chat:http://localhost:11434/v1/ --prompt_type=openai_chat --max_seq_len=8094
```

For OpenAI compatible services:

```bash
python generate.py --inference_server="openai_chat" --base_model=gpt-3.5-turbo
```

Sources: [docs/README_InferenceServers.md:30-100](), [docs/FAQ.md:367-379]()

## Running an OpenAI-Compatible API Server

h2oGPT can serve as an OpenAI-compatible API server that other applications can connect to.

```mermaid
flowchart TD
    subgraph "OpenAI-Compatible Server"
        ExternalClients["External Clients\n(OpenAI API Clients)"] -->|"REST API Calls"| H2OAPIServer["h2oGPT OpenAI API Server\n(port 5000)"]
        
        H2OAPIServer -->|"Uses"| H2OGPT["h2oGPT Instance"]
        
        H2OGPT -->|"Optional"| InferenceServer["Inference Server\n(vLLM, TGI, etc)"]
        
        InferenceServer -->|"Response"| H2OGPT
        H2OGPT -->|"Response"| H2OAPIServer
        H2OAPIServer -->|"Response"| ExternalClients
    end
```

To run h2oGPT as an OpenAI-compatible server:

```bash
python generate.py --openai_server=True --base_model=h2oai/h2ogpt-4096-llama2-7b-chat
```

To use multiple workers for parallel processing:

```bash
python generate.py --openai_server=True --openai_workers=2 --base_model=h2oai/h2ogpt-4096-llama2-7b-chat
```

This allows applications designed for OpenAI's API to use h2oGPT as a drop-in replacement.

Sources: [docs/FAQ.md:12-29](), [docs/README_InferenceServers.md:219-260]()

## Parallel and Isolated Deployment

h2oGPT supports running multiple isolated instances for better resource utilization and parallel processing.

### Parallel OpenAI Proxy Servers

```bash
python generate.py --openai_server=True --openai_workers=2 ...
```

### Parallel Ingestion Servers

```bash
python generate.py --function_server=True --function_server_workers=2 ...
```

Sources: [docs/FAQ.md:12-29]()

## Multi-Node Production Deployment Example

Below is a real-world example of how h2oGPT is deployed at gpt.h2o.ai:

```mermaid
flowchart TD
    subgraph "Production Deployment"
        Client["User/Client"] -->|"HTTPS"| NginxProxy["Nginx Proxy"]
        NginxProxy -->|"Forwards to"| Ngrok["Ngrok Service"]
        Ngrok -->|"Tunnels to"| H2OGPT["h2oGPT Gradio Server"]
        
        subgraph "Model Servers"
            VLLM_70B["vLLM Server\n(LLaMa-2-70B on 4xA100)"]
            VLLM_Mixtral["vLLM Server\n(Mixtral-8x7B)"]
            VLLM_Zephyr["vLLM Server\n(Zephyr-7B)"]
            VLLM_Mistral["vLLM Server\n(Mistral-7B)"]
            VLLM_CodeLLaMa["vLLM Server\n(CodeLLaMa-34B)"]
            VLLM_Capybara["vLLM Server\n(Capybara-34B)"]
            VLLM_Danube["vLLM Server\n(Danube-1.8B)"]
            VLLM_Gemma["vLLM Server\n(Gemma-7B)"]
            LLaVA["LLaVA Vision Model"]
        end
        
        H2OGPT -->|"model_lock"| VLLM_70B
        H2OGPT -->|"model_lock"| VLLM_Mixtral
        H2OGPT -->|"model_lock"| VLLM_Zephyr
        H2OGPT -->|"model_lock"| VLLM_Mistral
        H2OGPT -->|"model_lock"| VLLM_CodeLLaMa
        H2OGPT -->|"model_lock"| VLLM_Capybara
        H2OGPT -->|"model_lock"| VLLM_Danube
        H2OGPT -->|"model_lock"| VLLM_Gemma
        H2OGPT -->|"model_lock"| LLaVA
        
        subgraph "Auxiliary Services"
            direction LR
            ASTE["ASR Service"]
            TTS["TTS Service"]
            Caption["Caption Service"]
            DocTR["DocTR Service"]
            Embedding["Embedding Service"]
        end
        
        H2OGPT --> ASTE
        H2OGPT --> TTS
        H2OGPT --> Caption
        H2OGPT --> DocTR
        H2OGPT --> Embedding
    end
```

This setup includes:
- Multiple vLLM/TGI servers for different models
- Distributed GPUs across multiple machines
- Nginx proxy with Ngrok for public access
- Authentication and API key management
- Specialized services for ASR, TTS, captioning, etc.

Sources: [docs/FAQ.md:408-603]()

## Integration with Open Web UI

h2oGPT can be integrated with Open Web UI for an alternative user interface:

```bash
# Run h2oGPT with OpenAI server
python generate.py --save_dir=savegpt3internal --base_model=meta-llama/Meta-Llama-3-8B-Instruct --score_model=None --enable_tts=True --enable_stt=True --enable_image=True

# Run Open Web UI with h2oGPT as backend
docker run -d -p 3000:8080 \
-e WEBUI_NAME='h2oGPT' \
-e OPENAI_API_BASE_URL=http://0.0.0.0:5000/v1 \
-e OPENAI_API_KEY=$api_key \
... (additional configuration) \
--network host --name open-webui --restart always ghcr.io/open-webui/open-webui:main
```

Sources: [docs/FAQ.md:30-176]()

## Deployment Options Comparison

| Feature | Local | Docker | Kubernetes | Inference Server + Client |
|---------|-------|--------|------------|---------------------------|
| Ease of setup | High | Medium | Low | Medium |
| Resource isolation | None | High | High | High |
| Scalability | Limited | Medium | High | High |
| GPU utilization | Single system | Single system | Multiple nodes | Multiple nodes |
| Multi-model support | Limited by resources | Limited by resources | High | High |
| Production readiness | Low | Medium | High | High |
| Development speed | Fast | Medium | Slow | Medium |
| Typical use case | Development, testing | Single server deployment | Cloud deployment | Distributed model serving |

## Troubleshooting

Common deployment issues and solutions:

1. **Loading forever in UI**: Clear browser cache if you see 404 errors in the console
2. **Docker GPU access issues**: Verify NVIDIA Container Toolkit installation and proper permissions
3. **vLLM driver requirements**: vLLM >= 0.5.0 requires CUDA >= 12.4, or use `vllm/vllm-openai:v0.4.2`
4. **Out of memory errors**: Adjust batch sizes, max_tokens, or other parameters in the server configuration
5. **Connection issues**: Ensure proper network configuration, especially when running in distributed mode

Sources: [docs/FAQ.md:177-196](), [docs/README_InferenceServers.md:3-9]()

## Testing Deployments

To test your deployment:

1. **For vLLM/TGI servers**:
   ```bash
   curl http://localhost:5000/v1/completions \
       -H "Content-Type: application/json" \
       -d '{
       "model": "h2oai/h2ogpt-4096-llama2-7b-chat",
       "prompt": "San Francisco is a",
       "max_tokens": 7,
       "temperature": 0
       }'
   ```

2. **For OpenAI-compatible API**:
   ```python
   import os
   from openai import OpenAI
   base_url = 'http://localhost:5000/v1'
   client_args = dict(base_url=base_url, api_key='my_api_key')
   openai_client = OpenAI(**client_args)
   
   messages = [{'role': 'user', 'content': 'Who are you?'}]
   client_kwargs = dict(model='h2oai/h2ogpt-4096-llama2-70b-chat', max_tokens=200, stream=False, messages=messages)
   responses = openai_client.chat.completions.create(**client_kwargs)
   print(responses.choices[0].message.content)
   ```

Sources: [docs/README_InferenceServers.md:341-376](), [docs/README_InferenceServers.md:226-249](), [tests/test_inference_servers.py:1-188]()

---

