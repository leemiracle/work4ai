<!-- source: DeepWiki mcp.deepwiki.com · repo EthicalML/awesome-production-machine-learning · extra page Model Serving Platforms · fetched 2026-11-17 -->

# Model Serving Platforms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document catalogs production-ready model serving platforms that provide the runtime infrastructure for deploying machine learning models as APIs or services. These platforms handle model loading, request routing, batching, scaling, and resource management to enable efficient inference at scale.

For tools focused on optimizing inference performance through quantization, compilation, and hardware acceleration, see [Inference Optimization](#2.5.2). For orchestration frameworks that manage the entire ML training workflow, see [Model Training and Orchestration](#2.3.2).

**Sources**: [README.md:252-296]()

## Model Serving Architecture

Model serving platforms sit between trained models and production applications, providing abstraction layers for deployment, scaling, and management. The following diagram illustrates the typical architecture of model serving systems:

```mermaid
graph TB
    subgraph "Model Storage"
        MODEL_ARTIFACTS["Model Artifacts<br/>(ONNX, Safetensors, GGML)"]
        MODEL_REPO["Model Repository<br/>(S3, GCS, Local FS)"]
    end
    
    subgraph "Serving Platform Core"
        LOADER["Model Loader"]
        RUNTIME["Inference Runtime"]
        BATCHER["Dynamic Batching"]
        ROUTER["Request Router"]
        MEMORY["Memory Manager"]
    end
    
    subgraph "API Layer"
        REST["REST API"]
        GRPC["gRPC"]
        WEBSOCKET["WebSocket"]
    end
    
    subgraph "Client Applications"
        WEB["Web Apps"]
        MOBILE["Mobile Apps"]
        SERVICES["Microservices"]
    end
    
    MODEL_REPO --> LOADER
    MODEL_ARTIFACTS --> LOADER
    LOADER --> RUNTIME
    RUNTIME --> BATCHER
    BATCHER --> ROUTER
    ROUTER --> MEMORY
    
    MEMORY --> REST
    MEMORY --> GRPC
    MEMORY --> WEBSOCKET
    
    REST --> WEB
    GRPC --> SERVICES
    WEBSOCKET --> MOBILE
```

**Sources**: [README.md:252-296]()

## Platform Categories

Model serving platforms can be categorized by their target use case, framework support, and deployment environment:

| Category | Characteristics | Example Platforms |
|----------|----------------|-------------------|
| **General-Purpose** | Framework-agnostic, support multiple model formats | Triton, MLServer, Seldon Core |
| **LLM-Specific** | Optimized for large language models, specialized memory management | vLLM, TGI, LMDeploy, SGLang |
| **Framework-Native** | Deep integration with specific ML frameworks | TorchServe, TF Serving |
| **Cloud-Native** | Kubernetes-native, CRD-based, cloud platform integration | KServe, Seldon Core |
| **Edge/Local** | Designed for consumer hardware, resource-constrained environments | llama.cpp, LM Studio, Ollama |
| **Production Platforms** | Full MLOps lifecycle, monitoring, versioning | BentoML, MLRun, Lepton AI |

**Sources**: [README.md:252-296]()

## General-Purpose Model Serving Platforms

### High-Performance Inference Servers

```mermaid
graph LR
    subgraph "Triton Inference Server"
        TRITON_BACKEND["Backend Framework Support"]
        TRITON_MODELS["Model Repository"]
        TRITON_ENSEMBLE["Model Ensemble"]
        TRITON_METRICS["Prometheus Metrics"]
    end
    
    subgraph "BentoML"
        BENTOML_SERVICE["Service Definition"]
        BENTOML_RUNNER["Model Runner"]
        BENTOML_ADAPTER["Input/Output Adapters"]
        BENTOML_DEPLOY["Deployment Targets"]
    end
    
    subgraph "MLServer"
        MLSERVER_RUNTIME["Runtime Interface"]
        MLSERVER_PARALLEL["Parallel Inference"]
        MLSERVER_PROTOCOL["V2 Protocol"]
    end
    
    CLIENT["Client Request"] --> TRITON_MODELS
    CLIENT --> BENTOML_SERVICE
    CLIENT --> MLSERVER_PROTOCOL
```

**Sources**: [README.md:256](), [README.md:277](), [README.md:292]()

| Platform | Primary Language | Key Features | GitHub Stars |
|----------|-----------------|--------------|--------------|
| **Triton Inference Server** | C++ | Multi-framework, dynamic batching, model ensemble, GPU optimization | [triton-inference-server/server]() |
| **BentoML** | Python | Framework-agnostic, unified API, multi-model serving, easy deployment | [bentoml/BentoML]() |
| **MLServer** | Python | V2 inference protocol, parallel workers, Seldon integration | [SeldonIO/mlserver]() |
| **Seldon Core** | Python/Go | Kubernetes-native, multi-framework, explainability, drift detection | [SeldonIO/seldon-core]() |
| **Jina-serve** | Python | gRPC/HTTP/WebSocket, microservices architecture, cloud-native | [jina-ai/serve]() |

**Sources**: [README.md:256](), [README.md:265](), [README.md:277](), [README.md:285](), [README.md:292]()

### Framework-Specific Servers

| Platform | Framework | Description | Line Reference |
|----------|-----------|-------------|----------------|
| **TorchServe** | PyTorch | Official PyTorch serving, model archiver, metrics API | [README.md:290]() |
| **TensorFlow Serving** | TensorFlow | High-performance gRPC protocol, 100k+ RPS per core | [README.md:288]() |
| **DeepDetect** | Multiple | C++ server for TensorFlow, XGBoost, Caffe | [README.md:258]() |

**Sources**: [README.md:258](), [README.md:288](), [README.md:290]()

## LLM-Specific Serving Platforms

Large language model serving requires specialized techniques including paged attention, continuous batching, and efficient KV cache management. The following platforms are optimized for LLM inference:

### High-Throughput LLM Servers

```mermaid
graph TB
    subgraph "vLLM Engine"
        VLLM_SCHEDULER["PagedAttention Scheduler"]
        VLLM_CACHE["KV Cache Manager"]
        VLLM_BATCH["Continuous Batching"]
    end
    
    subgraph "Text Generation Inference"
        TGI_ROUTER["Request Router"]
        TGI_DECODE["Token Streaming"]
        TGI_QUANT["Quantization Support"]
    end
    
    subgraph "SGLang Runtime"
        SGLANG_RADIX["RadixAttention"]
        SGLANG_COMPILE["Compiled Graph"]
        SGLANG_MULTI["Multi-Modal Support"]
    end
    
    LLM_REQUEST["LLM API Request"] --> VLLM_SCHEDULER
    LLM_REQUEST --> TGI_ROUTER
    LLM_REQUEST --> SGLANG_RADIX
    
    VLLM_CACHE --> VLLM_BATCH
    TGI_QUANT --> TGI_DECODE
    SGLANG_COMPILE --> SGLANG_MULTI
```

**Sources**: [README.md:289](), [README.md:295](), [README.md:286]()

| Platform | Key Innovation | Supported Models | Description | Line Reference |
|----------|----------------|------------------|-------------|----------------|
| **vLLM** | PagedAttention | LLaMA, Mistral, GPT-2, BLOOM | High-throughput, memory-efficient LLM inference engine | [README.md:295]() |
| **Text Generation Inference** | Token streaming | HuggingFace models | Fast text generation with streaming support | [README.md:289]() |
| **SGLang** | RadixAttention | LLMs and VLMs | Fast serving for language and vision models | [README.md:286]() |
| **LMDeploy** | TurboMind engine | InternLM, LLaMA | Toolkit for compressing and deploying LLMs | [README.md:272]() |
| **LightLLM** | Token attention | Multiple LLMs | Python-based high-performance LLM serving | [README.md:271]() |
| **OpenLLM** | OpenAI-compatible API | LLaMA 3.1, Qwen2, Phi3 | Run any open-source LLM as OpenAI API | [README.md:280]() |

**Sources**: [README.md:271](), [README.md:272](), [README.md:280](), [README.md:286](), [README.md:289](), [README.md:295]()

### Local and Edge LLM Deployment

| Platform | Target Hardware | Description | Line Reference |
|----------|----------------|-------------|----------------|
| **llama.cpp** | CPU/GPU (quantized) | Efficient LLM inference in C++ with GGML format | [README.md:271]() |
| **Ollama** | Local machines | Get LLMs running locally with simple CLI | [README.md:451]() |
| **LM Studio** | Desktop (Windows/Mac/Linux) | Deploy LLMs locally on modest hardware | [README.md:273]() |
| **LocalAI** | CPU/GPU | OpenAI-compatible REST API for local inference | [README.md:274]() |
| **exo** | Distributed devices | Run AI cluster at home with everyday devices | [README.md:260]() |
| **IPEX-LLM** | Intel CPU/GPU | PyTorch library for LLMs on Intel hardware | [README.md:264]() |
| **PowerInfer** | CPU/GPU hybrid | Leverages activation locality for inference | [README.md:283]() |
| **AirLLM** | Low-memory GPU | Run 70B models on 4GB GPU without quantization | [README.md:254]() |

**Sources**: [README.md:254](), [README.md:260](), [README.md:264](), [README.md:271](), [README.md:273](), [README.md:274](), [README.md:283](), [README.md:451]()

## Cloud-Native and Kubernetes Platforms

### Kubernetes-Native Serving Architecture

```mermaid
graph TB
    subgraph "Kubernetes Cluster"
        subgraph "KServe Components"
            INFERENCESERVICE["InferenceService CRD"]
            PREDICTOR["Predictor"]
            TRANSFORMER["Transformer"]
            EXPLAINER["Explainer"]
        end
        
        subgraph "Knative Serving"
            KNATIVE_ROUTE["Routes"]
            KNATIVE_REVISION["Revisions"]
            KNATIVE_AUTOSCALE["Autoscaler"]
        end
        
        subgraph "Istio Service Mesh"
            ISTIO_GATEWAY["Gateway"]
            ISTIO_VS["VirtualService"]
        end
    end
    
    EXTERNAL_CLIENT["External Client"] --> ISTIO_GATEWAY
    ISTIO_GATEWAY --> KNATIVE_ROUTE
    KNATIVE_ROUTE --> INFERENCESERVICE
    INFERENCESERVICE --> PREDICTOR
    PREDICTOR --> TRANSFORMER
    TRANSFORMER --> EXPLAINER
    KNATIVE_AUTOSCALE --> KNATIVE_REVISION
```

**Sources**: [README.md:267](), [README.md:285]()

| Platform | Kubernetes Integration | Protocol Support | Features | Line Reference |
|----------|----------------------|------------------|----------|----------------|
| **KServe** | Native CRD | HTTP, gRPC | Multi-framework, autoscaling, canary rollouts | [README.md:267]() |
| **Seldon Core** | Deployment/CRD | REST, gRPC | Model explanations, drift detection, A/B testing | [README.md:285]() |
| **MLRun** | Native integration | HTTP | End-to-end MLOps, feature store integration | [README.md:276]() |
| **Nuclio** | Serverless functions | Multiple | Data-intensive workloads, GPU support | [README.md:279]() |

**Sources**: [README.md:267](), [README.md:276](), [README.md:279](), [README.md:285]()

## Production MLOps Platforms

Full-featured platforms that integrate model serving with the broader ML lifecycle:

```mermaid
graph LR
    subgraph "BentoML Workflow"
        BENTO_MODEL["Save Model"]
        BENTO_SERVICE["Define Service"]
        BENTO_BUILD["Build Bento"]
        BENTO_DEPLOY["Deploy"]
    end
    
    subgraph "MLRun Pipeline"
        MLRUN_TRAIN["Training"]
        MLRUN_REGISTER["Model Registry"]
        MLRUN_SERVE["Serving Function"]
        MLRUN_MONITOR["Monitoring"]
    end
    
    subgraph "SkyPilot Execution"
        SKYPILOT_TASK["Task Definition"]
        SKYPILOT_CLOUD["Cloud Selection"]
        SKYPILOT_SERVE["Serve Endpoint"]
    end
    
    BENTO_MODEL --> BENTO_SERVICE
    BENTO_SERVICE --> BENTO_BUILD
    BENTO_BUILD --> BENTO_DEPLOY
    
    MLRUN_TRAIN --> MLRUN_REGISTER
    MLRUN_REGISTER --> MLRUN_SERVE
    MLRUN_SERVE --> MLRUN_MONITOR
    
    SKYPILOT_TASK --> SKYPILOT_CLOUD
    SKYPILOT_CLOUD --> SKYPILOT_SERVE
```

**Sources**: [README.md:256](), [README.md:276](), [README.md:287]()

| Platform | Integration Scope | Key Capabilities | Line Reference |
|----------|------------------|------------------|----------------|
| **BentoML** | Full lifecycle | Model packaging, multi-model serving, deployment automation | [README.md:256]() |
| **MLRun** | Full MLOps | Feature store, pipelines, serving, monitoring | [README.md:276]() |
| **SkyPilot** | Multi-cloud | Cloud-agnostic deployment, cost optimization, GPU availability | [README.md:287]() |
| **Lepton AI** | Deployment | Simple Python-to-service, managed infrastructure | [README.md:270]() |
| **MindsDB** | Data integration | Serve and fine-tune from database/vector store | [README.md:275]() |

**Sources**: [README.md:256](), [README.md:270](), [README.md:275](), [README.md:276](), [README.md:287]()

## Specialized Serving Platforms

### Computer Vision Inference

| Platform | Specialization | Description | Line Reference |
|----------|---------------|-------------|----------------|
| **Inference** | CV models | Fast deployment for YOLO, CLIP, SAM, CogVLM via Docker | [README.md:262]() |
| **Infinity** | Embeddings/CLIP | High-throughput text embeddings and reranking | [README.md:263]() |

**Sources**: [README.md:262](), [README.md:263]()

### Enterprise and Development Platforms

| Platform | Target Use Case | Description | Line Reference |
|----------|----------------|-------------|----------------|
| **Agenta** | LLM apps | LLM playground, evaluation, deployment, observability | [README.md:253]() |
| **BISHENG** | Enterprise LLM | Open LLM devops platform for enterprise scenarios | [README.md:257]() |
| **Dify** | LLM apps | Workflow, RAG pipeline, agents, model management | [README.md:430]() |
| **Genkit** | AI apps | Framework for building AI apps with observability | [README.md:261]() |
| **Open WebUI** | Self-hosted | Offline-capable, supports multiple LLM runners | [README.md:282]() |

**Sources**: [README.md:253](), [README.md:257](), [README.md:261](), [README.md:282](), [README.md:430]()

## Advanced Serving Capabilities

### Multi-Model and Ensemble Serving

```mermaid
graph TB
    subgraph "Model Ensemble Pattern"
        REQUEST["Incoming Request"]
        PREPROCESSOR["Preprocessing Model"]
        MAIN_MODEL_1["Model A"]
        MAIN_MODEL_2["Model B"]
        ENSEMBLE["Ensemble Logic"]
        POSTPROCESSOR["Postprocessing"]
    end
    
    REQUEST --> PREPROCESSOR
    PREPROCESSOR --> MAIN_MODEL_1
    PREPROCESSOR --> MAIN_MODEL_2
    MAIN_MODEL_1 --> ENSEMBLE
    MAIN_MODEL_2 --> ENSEMBLE
    ENSEMBLE --> POSTPROCESSOR
    POSTPROCESSOR --> RESPONSE["Response"]
```

**Sources**: [README.md:292](), [README.md:256]()

Platforms supporting advanced serving patterns:

| Platform | Ensemble Support | Multi-Model | Pipeline Composition | Line Reference |
|----------|-----------------|-------------|---------------------|----------------|
| **Triton Inference Server** | Native | Yes | Model ensembles | [README.md:292]() |
| **BentoML** | Runners | Yes | Service composition | [README.md:256]() |
| **Seldon Core** | Graph-based | Yes | Complex DAGs | [README.md:285]() |
| **KServe** | Transformers | Yes | Pre/post processing | [README.md:267]() |

**Sources**: [README.md:256](), [README.md:267](), [README.md:285](), [README.md:292]()

## Platform Selection Matrix

The following table provides guidance for selecting model serving platforms based on requirements:

| Requirement | Recommended Platforms | Considerations |
|-------------|----------------------|----------------|
| **High-throughput LLM** | vLLM, SGLang, TGI | PagedAttention, continuous batching required |
| **Multi-framework support** | Triton, BentoML, MLServer | Need to serve PyTorch, TF, ONNX models |
| **Kubernetes deployment** | KServe, Seldon Core | Native CRDs, autoscaling, GitOps integration |
| **Local/edge deployment** | llama.cpp, Ollama, LocalAI | Resource constraints, quantization support |
| **Enterprise MLOps** | MLRun, BentoML, SkyPilot | Full lifecycle management, monitoring |
| **Computer vision** | Inference, Triton | Specialized CV model support |
| **OpenAI compatibility** | OpenLLM, LocalAI, vLLM | Drop-in replacement for OpenAI API |
| **Low latency** | Triton, TorchServe | Native C++, optimized backends |
| **Development/prototyping** | Ollama, LM Studio, Open WebUI | Easy setup, minimal configuration |

**Sources**: [README.md:252-296]()

## Deployment Patterns

### Request Routing and Load Balancing

```mermaid
graph TB
    subgraph "Load Balancer Layer"
        LB["Load Balancer"]
    end
    
    subgraph "Model Server Pool"
        SERVER_1["Model Server Instance 1<br/>Model Version A"]
        SERVER_2["Model Server Instance 2<br/>Model Version A"]
        SERVER_3["Model Server Instance 3<br/>Model Version B"]
    end
    
    subgraph "Routing Strategies"
        ROUND_ROBIN["Round Robin"]
        LEAST_CONN["Least Connections"]
        CANARY["Canary (10% to V-B)"]
        A_B["A/B Testing"]
    end
    
    CLIENT_REQUESTS["Client Requests"] --> LB
    LB --> SERVER_1
    LB --> SERVER_2
    LB --> SERVER_3
    
    ROUND_ROBIN -.-> LB
    LEAST_CONN -.-> LB
    CANARY -.-> LB
    A_B -.-> LB
```

**Sources**: [README.md:267](), [README.md:285](), [README.md:292]()

### Scaling Strategies

Model serving platforms employ various scaling mechanisms:

| Strategy | Implementation | Supported By | Description |
|----------|---------------|--------------|-------------|
| **Horizontal Pod Autoscaling** | Kubernetes HPA | KServe, Seldon Core | Scale replicas based on CPU/memory/custom metrics |
| **Knative Autoscaling** | Scale-to-zero | KServe, Nuclio | Scale down to zero when idle, cold-start on request |
| **Dynamic Batching** | Request aggregation | Triton, vLLM | Group multiple requests for efficient GPU utilization |
| **Multi-Instance GPU** | MIG partitioning | Triton, TorchServe | Partition single GPU for multiple model instances |

**Sources**: [README.md:267](), [README.md:279](), [README.md:285](), [README.md:292](), [README.md:295]()

## API Protocol Standards

### Inference Protocol Support

```mermaid
graph LR
    subgraph "Client SDKs"
        PYTHON_CLIENT["Python Client"]
        CURL_CLIENT["cURL/HTTP"]
        GRPC_CLIENT["gRPC Client"]
    end
    
    subgraph "Protocol Standards"
        REST_API["REST API"]
        GRPC_API["gRPC API"]
        V2_PROTOCOL["KServe V2 Protocol"]
        OPENAI_API["OpenAI API"]
    end
    
    subgraph "Server Implementations"
        TRITON_SERVER["Triton Server"]
        TORCHSERVE["TorchServe"]
        VLLM_SERVER["vLLM"]
    end
    
    PYTHON_CLIENT --> REST_API
    CURL_CLIENT --> REST_API
    GRPC_CLIENT --> GRPC_API
    
    REST_API --> TRITON_SERVER
    GRPC_API --> TRITON_SERVER
    V2_PROTOCOL --> TRITON_SERVER
    
    REST_API --> TORCHSERVE
    OPENAI_API --> VLLM_SERVER
```

**Sources**: [README.md:288](), [README.md:290](), [README.md:292](), [README.md:295]()

| Protocol | Format | Use Case | Supported Platforms |
|----------|--------|----------|---------------------|
| **REST/HTTP** | JSON | General purpose, web integration | Most platforms |
| **gRPC** | Protobuf | High performance, low latency | Triton, TF Serving, Jina-serve |
| **KServe V2** | JSON/Protobuf | Standard inference protocol | KServe, Triton, MLServer |
| **OpenAI API** | JSON | LLM compatibility | OpenLLM, vLLM, LocalAI, TGI |
| **WebSocket** | Binary/JSON | Streaming, bidirectional | Jina-serve, Open WebUI |

**Sources**: [README.md:265](), [README.md:267](), [README.md:274](), [README.md:277](), [README.md:280](), [README.md:282](), [README.md:288](), [README.md:289](), [README.md:292](), [README.md:295]()

## Monitoring and Observability Integration

Production model serving platforms provide observability through metrics, logging, and tracing:

| Platform | Metrics Export | Tracing | Health Checks | Line Reference |
|----------|---------------|---------|---------------|----------------|
| **Triton Inference Server** | Prometheus | Yes | HTTP endpoints | [README.md:292]() |
| **TorchServe** | Prometheus/CloudWatch | Custom | Metrics API | [README.md:290]() |
| **KServe** | Prometheus | Knative | Knative health | [README.md:267]() |
| **BentoML** | Prometheus | OpenTelemetry | Built-in | [README.md:256]() |
| **Seldon Core** | Prometheus | Jaeger/OpenTracing | Kubernetes probes | [README.md:285]() |

See [Evaluation and Monitoring](#2.6.1) for specialized observability tools like Langfuse, Langtrace, and Phoenix that integrate with these serving platforms.

**Sources**: [README.md:256](), [README.md:267](), [README.md:285](), [README.md:290](), [README.md:292]()

## Performance Optimization Features

### Memory Management Techniques

```mermaid
graph TB
    subgraph "vLLM PagedAttention"
        PAGED_KV["Paged KV Cache"]
        MEMORY_POOL["Memory Pool"]
        DYNAMIC_ALLOC["Dynamic Allocation"]
    end
    
    subgraph "Triton Dynamic Batching"
        BATCH_QUEUE["Request Queue"]
        BATCH_SCHEDULER["Batch Scheduler"]
        BATCH_EXEC["Batch Execution"]
    end
    
    subgraph "Model Parallelism"
        TENSOR_PARALLEL["Tensor Parallelism"]
        PIPELINE_PARALLEL["Pipeline Parallelism"]
        DATA_PARALLEL["Data Parallelism"]
    end
    
    INCOMING_REQUESTS["Incoming Requests"] --> BATCH_QUEUE
    BATCH_QUEUE --> BATCH_SCHEDULER
    BATCH_SCHEDULER --> BATCH_EXEC
    
    BATCH_EXEC --> PAGED_KV
    PAGED_KV --> MEMORY_POOL
    MEMORY_POOL --> DYNAMIC_ALLOC
    
    BATCH_EXEC --> TENSOR_PARALLEL
    BATCH_EXEC --> PIPELINE_PARALLEL
    BATCH_EXEC --> DATA_PARALLEL
```

**Sources**: [README.md:292](), [README.md:295]()

| Feature | Platforms | Benefit | Description |
|---------|-----------|---------|-------------|
| **PagedAttention** | vLLM, SGLang | 2-4x throughput | Non-contiguous memory for KV cache |
| **Dynamic Batching** | Triton, TorchServe | Higher GPU utilization | Automatic request batching |
| **Continuous Batching** | vLLM, TGI, LightLLM | Lower latency | Process requests as they arrive |
| **Multi-Instance GPU** | Triton | Resource isolation | GPU partitioning for multiple models |
| **Model Parallelism** | vLLM, Megatron-LM | Large model support | Distribute model across GPUs |

**Sources**: [README.md:271](), [README.md:289](), [README.md:290](), [README.md:292](), [README.md:295]()

## Model Format Compatibility

Platforms support various model serialization formats for deployment:

| Platform | ONNX | TorchScript | SavedModel | GGML | Safetensors | Custom |
|----------|------|-------------|------------|------|-------------|--------|
| **Triton** | ✓ | ✓ | ✓ | ✓ | ✓ | Backend API |
| **BentoML** | ✓ | ✓ | ✓ | ✗ | ✓ | Runners |
| **TorchServe** | ✗ | ✓ | ✗ | ✗ | ✓ | MAR format |
| **TF Serving** | ✗ | ✗ | ✓ | ✗ | ✗ | SavedModel only |
| **llama.cpp** | ✗ | ✗ | ✗ | ✓ | ✗ | GGUF |
| **vLLM** | ✗ | ✓ | ✗ | ✗ | ✓ | HF format |
| **KServe** | ✓ | ✓ | ✓ | ✗ | ✓ | Via runtimes |

See [Model Storage Optimisation](#2.4.2) for details on model formats like ONNX, Safetensors, and GGML.

**Sources**: [README.md:256](), [README.md:267](), [README.md:271](), [README.md:288](), [README.md:290](), [README.md:292](), [README.md:295]()

## Emerging Platforms and Research

Recent additions to the model serving ecosystem:

| Platform | Innovation | Status | Line Reference |
|----------|-----------|--------|----------------|
| **Dynamo** | Multi-node distributed inference | Production | [README.md:259]() |
| **KTransformers** | Cutting-edge LLM optimizations | Research | [README.md:268]() |
| **Mosec** | Rust-powered multi-stage pipeline | Production | [README.md:278]() |
| **Prompt2Model** | Natural language to deployment | Research | [README.md:284]() |
| **AITemplate** | CUDA/HIP code generation | Production | [README.md:255]() |

**Sources**: [README.md:255](), [README.md:259](), [README.md:268](), [README.md:278](), [README.md:284]()

## Platform Ecosystem Integration

### Cross-Tool Compatibility

```mermaid
graph TB
    subgraph "Training Frameworks"
        PYTORCH["PyTorch"]
        TENSORFLOW["TensorFlow"]
        JAXMODEL["JAX"]
    end
    
    subgraph "Model Optimization"
        ONNX_EXPORT["ONNX Export"]
        QUANTIZATION["Quantization<br/>(AutoGPTQ, AWQ)"]
        COMPILATION["TensorRT Compilation"]
    end
    
    subgraph "Serving Platforms"
        TRITON_SERVE["Triton Server"]
        VLLM_SERVE["vLLM"]
        BENTOML_SERVE["BentoML"]
    end
    
    subgraph "Monitoring"
        PROMETHEUS["Prometheus"]
        LANGFUSE["Langfuse"]
        PHOENIX["Phoenix"]
    end
    
    PYTORCH --> ONNX_EXPORT
    PYTORCH --> QUANTIZATION
    TENSORFLOW --> ONNX_EXPORT
    JAXMODEL --> ONNX_EXPORT
    
    ONNX_EXPORT --> COMPILATION
    QUANTIZATION --> VLLM_SERVE
    COMPILATION --> TRITON_SERVE
    ONNX_EXPORT --> BENTOML_SERVE
    
    TRITON_SERVE --> PROMETHEUS
    VLLM_SERVE --> LANGFUSE
    BENTOML_SERVE --> PHOENIX
```

**Sources**: [README.md:256](), [README.md:292](), [README.md:295](), [README.md:321](), [README.md:342]()

## Getting Started Examples

### Typical Deployment Workflows

**BentoML Workflow**:
```
1. Save model: bentoml.pytorch.save_model()
2. Define service: @bentoml.service()
3. Build bento: bentoml build
4. Deploy: bentoml serve / bentoml containerize
```

**vLLM Workflow**:
```
1. Install: pip install vllm
2. Start server: python -m vllm.entrypoints.openai.api_server --model <model_name>
3. Query: curl http://localhost:8000/v1/completions
```

**KServe Workflow**:
```
1. Create InferenceService YAML
2. Apply: kubectl apply -f inference_service.yaml
3. Query: curl http://<service_url>/v1/models/<model>:predict
```

**TorchServe Workflow**:
```
1. Archive model: torch-model-archiver
2. Start server: torchserve --start --model-store <path>
3. Register: curl -X POST http://localhost:8081/models?url=<model.mar>
```

**Sources**: [README.md:256](), [README.md:267](), [README.md:290](), [README.md:295]()

## Summary

Model serving platforms provide the critical infrastructure layer between trained ML models and production applications. The choice of platform depends on multiple factors:

- **Model Type**: LLMs require specialized platforms (vLLM, TGI) vs. general ML models (Triton, BentoML)
- **Deployment Target**: Cloud Kubernetes (KServe), edge devices (llama.cpp), or enterprise data centers
- **Performance Requirements**: Latency-sensitive applications need C++ servers (Triton, TF Serving)
- **Framework Support**: Single-framework vs. multi-framework serving needs
- **Operational Maturity**: Full MLOps platforms (MLRun, BentoML) vs. standalone servers

The ecosystem continues to evolve with innovations in memory management (PagedAttention), batching strategies (continuous batching), and hardware optimization (tensor parallelism, quantization). Integration with [Inference Optimization](#2.5.2) tools and [Evaluation and Monitoring](#2.6.1) platforms provides end-to-end production ML infrastructure.

**Sources**: [README.md:252-296]()

---

