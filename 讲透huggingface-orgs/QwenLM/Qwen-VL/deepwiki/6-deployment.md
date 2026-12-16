<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen-VL · page 6 Deployment · fetched 2026-11-18 -->

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [BUILD.md](BUILD.md)
- [README.md](README.md)

</details>



## Overview

This document provides a comprehensive guide to deploying Qwen-VL models in production environments. It covers the available deployment options, requirements, and step-by-step instructions for setting up each deployment method. The focus is on three main deployment approaches: Web Demo, OpenAI-compatible API, and Docker deployment.

For information about model fine-tuning, see [Fine-tuning](#5).

Sources: [README.md:1073-1088]()

## Deployment Options

Qwen-VL models can be deployed in several ways depending on your use case and requirements. The following diagram illustrates the primary deployment options available:

```mermaid
flowchart TD
    subgraph "Deployment Methods"
        WebDemo["Web Demo Interface"]
        OpenAIAPI["OpenAI-compatible API"]
        Int4API["Int4 Quantized API"]
        Docker["Docker Containers"]
    end
    
    subgraph "Configuration Files"
        DockerfileWeb["Dockerfile.qwendemo"]
        DockerfileAPI["Dockerfile.qwenopenai"]
        DockerfileInt4["Dockerfile.qwenint4openai"]
    end
    
    subgraph "Model Options"
        QwenVL["Qwen-VL"]
        QwenVLChat["Qwen-VL-Chat"]
        QwenVLChatInt4["Qwen-VL-Chat-Int4"]
    end
    
    WebDemo --> DockerfileWeb
    OpenAIAPI --> DockerfileAPI
    Int4API --> DockerfileInt4
    
    DockerfileWeb --> QwenVLChat
    DockerfileAPI --> QwenVLChat
    DockerfileInt4 --> QwenVLChatInt4
    
    Docker --> DockerfileWeb
    Docker --> DockerfileAPI
    Docker --> DockerfileInt4
```

Sources: [BUILD.md:1-41]()

## Deployment Requirements

Before deploying Qwen-VL models, ensure your environment meets the following requirements:

| Requirement | Specification |
|-------------|--------------|
| Python      | 3.8 and above |
| PyTorch     | 1.12 and above (2.0+ recommended) |
| CUDA        | 11.4 and above (for GPU users) |
| Memory      | 16GB+ RAM recommended |
| GPU Memory  | 24GB+ recommended for full models, 12GB+ for Int4 quantized models |

Additional package requirements vary based on the deployment method chosen.

Sources: [README.md:650-655]()

## Web Demo Deployment

The web demo provides an interactive interface for users to interact with Qwen-VL models through a browser.

### Installation

To set up the web demo, first install the required packages:

```bash
pip install -r requirements_web_demo.txt
```

### Running the Web Demo

After installing the requirements, you can run the web demo using:

```bash
python web_demo_mm.py
```

This will start a local web server, and you can access the demo by clicking on the generated link in your terminal.

### Docker Deployment for Web Demo

For containerized deployment, you can use Docker:

1. **Build the Docker image**:
```bash
docker build -t qwen-vl-chat:webdemo --platform linux/amd64 -f Dockerfile.qwendemo .
```

2. **Run the Docker container**:
```bash
docker run -it --gpus device=0 -d --restart always -v /var/run/docker.sock:/var/run/docker.sock --name qwen-vl-chat -p 8000:8000 --user=20001:20001 --platform linux/amd64 qwen-vl-chat:webdemo
```

The web demo will be accessible at `http://localhost:8000`.

```mermaid
sequenceDiagram
    participant "User" as U
    participant "Web Browser" as B
    participant "Web Server" as S
    participant "Qwen-VL-Chat Model" as M
    
    U->>B: Access Web Demo URL
    B->>S: HTTP Request
    S->>B: Serve Web Interface
    U->>B: Input text and/or images
    B->>S: Send input to server
    S->>M: Process input with model
    M->>S: Generate response
    S->>B: Return model output
    B->>U: Display response
```

Sources: [README.md:1074-1088](), [BUILD.md:1-13]()

## OpenAI API Compatibility

Qwen-VL models can be deployed with an OpenAI-compatible API interface, allowing integration with existing applications that use the OpenAI API format.

### Standard API Deployment

1. **Build the Docker image**:
```bash
docker build -t qwen-vl-chat:openai --platform linux/amd64 -f Dockerfile.qwenopenai .
```

2. **Run the Docker container**:
```bash
docker run -it --gpus device=0 -d --restart always -v /var/run/docker.sock:/var/run/docker.sock --name qwen-vl-chat -p 8080:8080 --user=20001:20001 --platform linux/amd64 qwen-vl-chat:openai
```

The API will be accessible at `http://localhost:8080`.

### Int4 Quantized API Deployment

For improved performance and reduced memory usage, you can deploy the Int4 quantized version of the model:

1. **Build the Docker image**:
```bash
docker build -t qwen-vl-chat:int4-openai --platform linux/amd64 -f Dockerfile.qwenint4openai .
```

2. **Run the Docker container**:
```bash
docker run -it --gpus device=0 -d --restart always -v /var/run/docker.sock:/var/run/docker.sock --name qwen-vl-chat-int4 -p 8080:8080 --user=20001:20001 --platform linux/amd64 qwen-vl-chat:int4-openai
```

```mermaid
flowchart LR
    subgraph "Client Applications"
        Client1["Web App"]
        Client2["Mobile App"]
        Client3["Desktop App"]
    end
    
    subgraph "API Gateway"
        APIServer["OpenAI-compatible API Server"]
    end
    
    subgraph "Model Backend"
        QwenVLChatMod["Qwen-VL-Chat Model"]
        QwenVLChatInt4Mod["Qwen-VL-Chat-Int4 Model"]
    end
    
    Client1 --> APIServer
    Client2 --> APIServer
    Client3 --> APIServer
    
    APIServer --> QwenVLChatMod
    APIServer --> QwenVLChatInt4Mod
```

Sources: [BUILD.md:15-41]()

## Performance Considerations

### Int4 Quantization Benefits

The Int4 quantized model (`Qwen-VL-Chat-Int4`) provides significant performance improvements and reduced memory usage with minimal impact on model quality:

| Metric | BF16 Model | Int4 Model |
|--------|------------|------------|
| TouchStone ZH Score | 401.2 | 386.6 |
| TouchStone EN Score | 645.2 | 651.4 |
| Speed (2048 tokens) | 28.87 tokens/s | 37.79 tokens/s |
| Speed (8192 tokens) | 24.32 tokens/s | 34.34 tokens/s |
| Peak Memory (2048 tokens) | 22.60GB | 11.82GB |
| Peak Memory (8192 tokens) | 28.01GB | 17.23GB |

The Int4 quantized model is recommended for production deployments where memory efficiency and inference speed are important considerations.

```mermaid
flowchart TD
    subgraph "Model Selection Decision"
        Start["Select Deployment Model"]
        CheckMemory{"Is memory limited?"}
        CheckSpeed{"Is inference speed critical?"}
        CheckQuality{"Is maximum quality essential?"}
        UseBF16["Use BF16 Model\n(Qwen-VL-Chat)"]
        UseInt4["Use Int4 Model\n(Qwen-VL-Chat-Int4)"]
    end
    
    Start --> CheckMemory
    CheckMemory -->|"Yes"| UseInt4
    CheckMemory -->|"No"| CheckSpeed
    CheckSpeed -->|"Yes"| UseInt4
    CheckSpeed -->|"No"| CheckQuality
    CheckQuality -->|"Yes"| UseBF16
    CheckQuality -->|"No"| UseInt4
```

Sources: [README.md:872-901]()

## Integration Methods

When deploying Qwen-VL models, you can integrate them into your applications using several methods:

### Hugging Face Transformers Integration

For Python applications, you can use the Hugging Face Transformers library:

```python
from transformers import AutoModelForCausalLM, AutoTokenizer
from transformers.generation import GenerationConfig

tokenizer = AutoTokenizer.from_pretrained("Qwen/Qwen-VL-Chat", trust_remote_code=True)
model = AutoModelForCausalLM.from_pretrained("Qwen/Qwen-VL-Chat", device_map="cuda", trust_remote_code=True).eval()

# Set generation config
model.generation_config = GenerationConfig.from_pretrained("Qwen/Qwen-VL-Chat", trust_remote_code=True)

# Use the model
query = tokenizer.from_list_format([
    {'image': 'path_to_image.jpg'},
    {'text': 'Describe this image'},
])
response, history = model.chat(tokenizer, query=query, history=None)
```

### ModelScope Integration

Alternatively, you can use ModelScope for model access:

```python
from modelscope import snapshot_download, AutoModelForCausalLM, AutoTokenizer

model_id = 'qwen/Qwen-VL-Chat'
model_dir = snapshot_download(model_id)

tokenizer = AutoTokenizer.from_pretrained(model_dir, trust_remote_code=True)
model = AutoModelForCausalLM.from_pretrained(model_dir, device_map="auto", trust_remote_code=True).eval()

# Use the model
image_path = 'path_to_image.jpg'
response, history = model.chat(tokenizer, query=f'<img>{image_path}</img>What is this?', history=None)
```

### Integration with Int4 Quantized Models

For the Int4 quantized model, first install the required packages:

```bash
pip install optimum
git clone https://github.com/JustinLin610/AutoGPTQ.git & cd AutoGPTQ
pip install -v .
```

Then load the model:

```python
from transformers import AutoModelForCausalLM, AutoTokenizer

tokenizer = AutoTokenizer.from_pretrained("Qwen/Qwen-VL-Chat-Int4", trust_remote_code=True)
model = AutoModelForCausalLM.from_pretrained(
    "Qwen/Qwen-VL-Chat-Int4",
    device_map="auto",
    trust_remote_code=True
).eval()
```

```mermaid
flowchart TB
    subgraph "Integration Methods"
        HF["Hugging Face\nTransformers"]
        MS["ModelScope"]
        PT["PyTorch Direct"]
    end
    
    subgraph "Model Access"
        RemoteHF["Remote HF\nModel Repository"]
        RemoteMS["Remote ModelScope\nModel Repository"]
        LocalFiles["Local Model Files"]
    end
    
    subgraph "Application"
        WebApp["Web Application"]
        APIService["API Service"]
        BatchProcess["Batch Processing"]
    end
    
    HF --> RemoteHF
    MS --> RemoteMS
    HF --> LocalFiles
    MS --> LocalFiles
    PT --> LocalFiles
    
    RemoteHF --> WebApp
    RemoteHF --> APIService
    RemoteHF --> BatchProcess
    RemoteMS --> WebApp
    RemoteMS --> APIService
    RemoteMS --> BatchProcess
    LocalFiles --> WebApp
    LocalFiles --> APIService
    LocalFiles --> BatchProcess
```

Sources: [README.md:658-901]()

## Troubleshooting

Common issues that may arise during deployment and their solutions:

| Issue | Solution |
|-------|----------|
| Out of memory errors | Use the Int4 quantized model or reduce batch size |
| Slow inference | Enable GPU acceleration, use Int4 model, or optimize input processing |
| Docker build failures | Ensure correct Docker version and platform compatibility |
| API connection issues | Check port mappings and network configurations |
| Model loading errors | Verify correct model paths and trust_remote_code parameter |

For additional troubleshooting guidance, see the FAQ section of the repository: [README.md:1091-1093]()

Sources: [README.md:1091-1093]()

## Conclusion

This guide covered the deployment options for Qwen-VL models, including Web Demo, OpenAI-compatible API, and Docker deployments. We also discussed performance considerations with Int4 quantization and various integration methods using Hugging Face Transformers and ModelScope.

Choose the deployment method that best fits your requirements for performance, memory usage, and integration with existing systems.

For more details on specific aspects of Qwen-VL, refer to the following resources:
- [Getting Started](#3) - For basic setup and initial model usage
- [Fine-tuning](#5) - For customizing the model for specific tasks
- [Web Demo](#6.1) - For detailed information on the web demo deployment
- [OpenAI API Compatibility](#6.2) - For more details on API integration
- [Docker Deployment](#6.3) - For in-depth Docker deployment guidance

Sources: [README.md:1-1119](), [BUILD.md:1-41]()

---

