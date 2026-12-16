<!-- source: DeepWiki mcp.deepwiki.com · repo getumbrel/llama-gpt · page 5 Usage Guide · fetched 2026-11-19 -->

# Usage Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This guide provides instructions for using LlamaGPT after successful deployment. It covers both the web interface and OpenAI-compatible API usage. For information about installation, see [Installation and Deployment](#2).

## Accessing LlamaGPT

After deployment, LlamaGPT provides two main interfaces:

1. **Web UI**: A ChatGPT-like interface at http://localhost:3000
2. **OpenAI-compatible API**: Available at http://localhost:3001

**Web Interface Flow Diagram**

```mermaid
graph TD
    User["User"] --> WebUI["Web UI (localhost:3000)"]
    ExternalApp["External Application"] --> OAIAPI["OpenAI-compatible API (localhost:3001)"]
    
    WebUI --> BackendAPI["llama-gpt-api"]
    OAIAPI --> BackendAPI
    
    BackendAPI --> LlamaCpp["llama.cpp"]
    LlamaCpp --> Model["/models Volume"]
```

Sources: [README.md:43-47]()

## Using the Web Interface

Once LlamaGPT is running, you can access the web interface by opening a web browser and navigating to http://localhost:3000. The interface is available when you see this message in your terminal:

```
llama-gpt-ui_1   | ready - started server on 0.0.0.0:3000, url: http://localhost:3000
```

### Chat Interface

1. When you first open the interface, you'll see a clean chat interface similar to ChatGPT
2. Type your prompt in the input field at the bottom of the screen
3. Press Enter or click the send button to submit your prompt
4. The model will generate a response in real-time

You can start a new conversation by clicking the "New Chat" button.

**Chat Request Flow Diagram**

```mermaid
sequenceDiagram
    actor User
    participant UI as "llama-gpt-ui"
    participant API as "llama-gpt-api"
    participant LLM as "llama.cpp Model"
    
    User->>UI: Enter prompt
    UI->>API: POST /api/chat with prompt
    API->>LLM: Process prompt through llama.cpp
    LLM-->>API: Stream generated tokens
    API-->>UI: Stream response as Server-Sent Events
    UI-->>User: Display response in message list
```

Sources: [README.md:51-53]()

## Using the OpenAI-compatible API

LlamaGPT provides an OpenAI-compatible API for integration with external applications. This allows you to use LlamaGPT with tools that support the OpenAI API format.

### API Documentation

The API documentation is available at http://localhost:3001/docs with detailed reference of all endpoints and parameters.

### Key API Endpoints

The API provides these endpoints:

- `/v1/chat/completions`: Generate a response based on a conversation history
- `/v1/completions`: Generate a completion for a given prompt
- `/v1/models`: List available models

### Making API Calls

The API is compatible with OpenAI's API. Here's an example call to the /v1/chat/completions endpoint:

```bash
curl http://localhost:3001/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{
    "model": "llama",
    "messages": [
      {
        "role": "system",
        "content": "You are a helpful assistant."
      },
      {
        "role": "user",
        "content": "Tell me about LlamaGPT."
      }
    ],
    "temperature": 0.7
  }'
```

For streaming responses, add the `stream: true` parameter:

```bash
curl http://localhost:3001/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{
    "model": "llama",
    "messages": [
      {
        "role": "system",
        "content": "You are a helpful assistant."
      },
      {
        "role": "user",
        "content": "Tell me about LlamaGPT."
      }
    ],
    "temperature": 0.7,
    "stream": true
  }'
```

**API Request Flow Diagram**

```mermaid
graph TD
    Client["Client Application"] -->|"POST"| APIEndpoint["/v1/chat/completions"]
    
    subgraph "llama-gpt-api Service"
        APIEndpoint --> Handler["Request Handler"]
        Handler --> Params["Parameter Processing"]
        Params --> LlamaModel["Llama Model Interface"]
        LlamaModel --> ModelInference["Model Inference"]
        ModelInference --> ResponseGen["Response Generation"]
        ResponseGen --> StreamHandler["Stream Handler (if stream=true)"]
        ResponseGen --> DirectResponse["Direct Response (if stream=false)"]
    end
    
    StreamHandler -->|"Server-Sent Events"| Client
    DirectResponse -->|"JSON Response"| Client
```

Sources: [README.md:166-170]()

## Supported Models

LlamaGPT supports several models with different capabilities and performance characteristics. The model is specified during deployment with the `--model` parameter.

| Model | Size | Download Size | Memory Required | Best Use Cases |
|-------|------|--------------|-----------------|----------------|
| Nous Hermes Llama 2 7B | 7B | 3.79GB | 6.29GB | General chat, resource-constrained devices |
| Nous Hermes Llama 2 13B | 13B | 7.32GB | 9.82GB | Better reasoning, more coherent responses |
| Nous Hermes Llama 2 70B | 70B | 38.87GB | 41.37GB | Complex reasoning, highest quality responses |
| Code Llama 7B | 7B | 4.24GB | 6.74GB | Programming assistance on limited hardware |
| Code Llama 13B | 13B | 8.06GB | 10.56GB | Better code generation and understanding |
| Phind Code Llama 34B | 34B | 20.22GB | 22.72GB | Advanced coding tasks, debugging |

### Model Selection Guidelines

- **7B models**: Good for basic chat and coding assistance on devices with limited RAM (8-16GB)
- **13B models**: Better quality responses for devices with 16GB+ RAM
- **34B/70B models**: Highest quality but require 32GB+ RAM and have slower response times

Sources: [README.md:55-66]()

## Performance Considerations

LlamaGPT's performance varies significantly based on hardware and model size.

### Generation Speed Benchmarks

**Nous Hermes Llama 2 7B Chat**

| Device | Generation Speed |
|--------|-----------------|
| M1 Max MacBook Pro (64GB RAM) | 54 tokens/sec |
| GCP c2-standard-16 vCPU (64 GB RAM) | 16.7 tokens/sec |
| Ryzen 5700G 4.4GHz 4c (16 GB RAM) | 11.50 tokens/sec |
| GCP c2-standard-4 vCPU (16 GB RAM) | 4.3 tokens/sec |
| Umbrel Home (16GB RAM) | 2.7 tokens/sec |
| Raspberry Pi 4 (8GB RAM) | 0.9 tokens/sec |

**Nous Hermes Llama 2 70B Chat**

| Device | Generation Speed |
|--------|-----------------|
| M1 Max MacBook Pro (64GB RAM) | 4.8 tokens/sec |
| GCP c2-standard-16 vCPU (64 GB RAM) | 1.62 tokens/sec |

For details on other models, see the benchmarks in the README.

### Hardware Acceleration Options

```mermaid
graph TD
    subgraph "Deployment Options"
        CPUOnly["CPU Only: ./run.sh --model 7b"] --> BasicPerf["Standard Performance"]
        CUDA["NVIDIA GPU: ./run.sh --model 7b --with-cuda"] --> EnhancedPerf["Enhanced Performance"]
        Metal["M1/M2 Mac: ./run-mac.sh --model 7b"] --> EnhancedPerf
    end
    
    subgraph "Model Size Impact"
        Model7B["7B Model: ~6.3GB Memory"] --> Perf7B["Fast Response"]
        Model13B["13B Model: ~9.8GB Memory"] --> Perf13B["Medium Response"]
        Model70B["70B Model: ~41.4GB Memory"] --> Perf70B["Slow Response"]
    end
```

### Optimization Tips

- For NVIDIA GPU users, use the `--with-cuda` flag for significant speed improvements
- M1/M2 Mac users should use the specialized `run-mac.sh` script for Metal acceleration
- Choose a smaller model size if response speed is critical and your hardware is limited
- For deterministic and potentially faster responses, use lower temperature values (0-0.3)

Sources: [README.md:170-220]()

## Troubleshooting

### First Run

On the first run, it takes time for the model to download to the `/models` directory. During this period, you may see output like:

```
llama-gpt-llama-gpt-ui-1 | [INFO wait] Host [llama-gpt-api-13b:8000] not yet available...
```

This is normal. Once the model has been downloaded and loaded, you'll see:

```
llama-gpt-ui_1 | ready - started server on 0.0.0.0:3000, url: http://localhost:3000
```

### Common Issues

- **Slow response times**: Check if you're using a model that's too large for your hardware
- **Out of memory errors**: Switch to a smaller model or ensure your system has enough RAM
- **No response from API**: Make sure both the API and UI services are running correctly

To stop LlamaGPT, press `Ctrl + C` in the terminal where it's running.

Sources: [README.md:130-142]()

---

