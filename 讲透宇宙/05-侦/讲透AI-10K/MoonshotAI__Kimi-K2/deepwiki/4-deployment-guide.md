<!-- source: DeepWiki mcp.deepwiki.com · repo MoonshotAI/Kimi-K2 · page 4 Deployment Guide · fetched 2026-11-19 -->

# Deployment Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/deploy_guidance.md](docs/deploy_guidance.md)

</details>



This document provides comprehensive instructions for deploying Kimi K2 models in production environments. It covers hardware requirements, supported inference engines, parallelism strategies, and multi-node configurations across different deployment scenarios.

For basic usage and API access, see [Getting Started](#3). For detailed tool calling implementation, see [Tool Calling](#5).

## Deployment Architecture Overview

Kimi K2 deployment involves multiple components working together to provide inference services. The system supports various inference engines and parallelism strategies to optimize performance across different hardware configurations.

### Kimi K2 Deployment Stack

```mermaid
graph TB
    subgraph "Model Distribution"
        HuggingFace["HuggingFace Hub<br/>moonshotai/Kimi-K2-Instruct"]
        ModelFormat["block-fp8 format<br/>.safetensors files"]
        ConfigFiles["Configuration Files<br/>config.json, tokenizer files"]
    end
    
    subgraph "Inference Engine Layer"
        vLLM["vLLM Engine<br/>--tensor-parallel-size<br/>--data-parallel-size"]
        SGLang["SGLang Engine<br/>--tp --dp-size<br/>--disaggregation-mode"]
        KTransformers["KTransformers<br/>--gguf_path<br/>--optimize_config_path"]
        TensorRT["TensorRT-LLM<br/>--tp_size --ep_size<br/>mpirun launcher"]
    end
    
    subgraph "Parallelism Configuration"
        TensorParallel["Tensor Parallelism<br/>≤ 16 GPUs"]
        DataExpertParallel["Data + Expert Parallelism<br/>16+ GPUs"]
        PrefillDecode["Prefill-Decode Split<br/>4P + 12D configuration"]
    end
    
    subgraph "Hardware Platforms"
        H200["H200 GPUs<br/>High Memory"]
        H20["H20 GPUs<br/>Cost Optimized"]
        MultiNode["Multi-node Clusters<br/>MPI coordination"]
    end
    
    subgraph "Tool Calling Support"
        ToolParser["--tool-call-parser kimi_k2"]
        AutoToolChoice["--enable-auto-tool-choice"]
        ManualParsing["Manual tool parsing<br/>model_type workaround"]
    end
    
    HuggingFace --> ModelFormat
    ModelFormat --> vLLM
    ModelFormat --> SGLang
    ModelFormat --> KTransformers
    ModelFormat --> TensorRT
    
    vLLM --> TensorParallel
    vLLM --> DataExpertParallel
    SGLang --> TensorParallel
    SGLang --> PrefillDecode
    TensorRT --> DataExpertParallel
    KTransformers --> TensorParallel
    
    TensorParallel --> H200
    DataExpertParallel --> H200
    PrefillDecode --> MultiNode
    
    vLLM --> ToolParser
    SGLang --> ToolParser
    TensorRT --> ManualParsing
    
    ToolParser --> AutoToolChoice
```

Sources: [README.md:651-667](), [docs/deploy_guidance.md:1-197]()

## Hardware Requirements

### Minimum Configuration

The smallest deployment unit for Kimi K2 with FP8 weights and 128K sequence length requires **16 GPUs** on mainstream H200 or H20 platforms. This can be achieved through either Tensor Parallelism (TP) or Data Parallelism + Expert Parallelism (DP+EP).

### Scaling Considerations

```mermaid
graph LR
    subgraph "GPU Count vs Strategy"
        Single["≤ 16 GPUs<br/>Tensor Parallelism"]
        Multiple["16+ GPUs<br/>Data + Expert Parallelism"]
        Massive["64+ GPUs<br/>Prefill-Decode Disaggregation"]
    end
    
    subgraph "Hardware Platforms"
        H200Platform["H200 GPUs<br/>High throughput<br/>Large batch sizes"]
        H20Platform["H20 GPUs<br/>Cost optimized<br/>Lower memory"]
        CPUPlatform["CPU Deployment<br/>GGUF format<br/>ktransformers"]
    end
    
    subgraph "Memory Configuration"
        MemoryUtil["--gpu-memory-utilization 0.85"]
        StaticFraction["--mem-fraction-static 0.85"]
        KVCache["--kv_cache_free_gpu_memory_fraction 0.95"]
    end
    
    Single --> H200Platform
    Multiple --> H200Platform
    Massive --> H200Platform
    Single --> H20Platform
    Multiple --> H20Platform
    
    H200Platform --> MemoryUtil
    H20Platform --> StaticFraction
    H200Platform --> KVCache
```

Sources: [docs/deploy_guidance.md:8-10](), [docs/deploy_guidance.md:40-44]()

## Inference Engine Configuration

### vLLM Engine

vLLM provides the most straightforward deployment path with comprehensive tool calling support through the `--tool-call-parser kimi_k2` parameter.

#### Tensor Parallelism Configuration

For deployments with 16 or fewer GPUs, use pure tensor parallelism:

```mermaid
graph TB
    subgraph "vLLM TP Configuration"
        ModelPath["$MODEL_PATH<br/>HuggingFace checkpoint"]
        LaunchCmd["vllm serve command"]
        TPSize["--tensor-parallel-size 16"]
        ToolSupport["--enable-auto-tool-choice<br/>--tool-call-parser kimi_k2"]
        ServerConfig["--port 8000<br/>--served-model-name kimi-k2"]
    end
    
    subgraph "Runtime Parameters"
        TrustCode["--trust-remote-code"]
        ModelName["kimi-k2 served model"]
        ToolParser["kimi_k2 parser"]
    end
    
    ModelPath --> LaunchCmd
    LaunchCmd --> TPSize
    LaunchCmd --> ToolSupport
    LaunchCmd --> ServerConfig
    LaunchCmd --> TrustCode
    
    TPSize --> ModelName
    ToolSupport --> ToolParser
```

Sources: [docs/deploy_guidance.md:12-32]()

#### Data Parallelism + Expert Parallelism

For larger deployments requiring more than 16 GPUs:

```mermaid
graph TB
    subgraph "Multi-node DP+EP Setup"
        Node0["Node 0 (Master)<br/>--data-parallel-address $MASTER_IP"]
        Node1["Node 1 (Worker)<br/>--headless --data-parallel-start-rank 8"]
        
        DPConfig["--data-parallel-size 16<br/>--data-parallel-size-local 8"]
        EPConfig["--enable-expert-parallel"]
        BatchConfig["--max-num-batched-tokens 8192<br/>--max-num-seqs 256"]
    end
    
    subgraph "Performance Optimizations"
        MemoryUtil["--gpu-memory-utilization 0.85"]
        DeepEP["DeepEP library"]
        DeepGEMM["DeepGEMM library"]
    end
    
    Node0 --> DPConfig
    Node1 --> DPConfig
    DPConfig --> EPConfig
    EPConfig --> BatchConfig
    BatchConfig --> MemoryUtil
    
    DeepEP --> EPConfig
    DeepGEMM --> EPConfig
```

Sources: [docs/deploy_guidance.md:34-44]()

### SGLang Engine

SGLang supports advanced features like prefill-decode disaggregation for large-scale deployments.

#### Prefill-Decode Disaggregation

```mermaid
graph TB
    subgraph "SGLang Disaggregation Architecture"
        PrefillNodes["Prefill Nodes (4P)<br/>--disaggregation-mode prefill<br/>--tp-size 32 --dp-size 32"]
        DecodeNodes["Decode Nodes (12D)<br/>--disaggregation-mode decode<br/>--tp-size 96 --dp-size 96"]
        LoadBalancer["Load Balancer (pdlb)<br/>sglang.srt.disaggregation.launch_lb"]
    end
    
    subgraph "Prefill Configuration"
        PrefillConfig["--enable-deepep-moe<br/>--chunked-prefill-size 131072<br/>--max-running-requests 1024"]
        PrefillEnv["MC_TE_METRIC=true<br/>SGLANG_DISAGGREGATION_*"]
    end
    
    subgraph "Decode Configuration"
        DecodeConfig["--context-length 2176<br/>--cuda-graph-bs 480<br/>--max-running-requests 46080"]
        DecodeEnv["SGLANG_DEEPEP_NUM_MAX_DISPATCH_TOKENS_PER_RANK=480"]
    end
    
    PrefillNodes --> PrefillConfig
    PrefillNodes --> PrefillEnv
    DecodeNodes --> DecodeConfig
    DecodeNodes --> DecodeEnv
    
    PrefillNodes --> LoadBalancer
    DecodeNodes --> LoadBalancer
```

Sources: [docs/deploy_guidance.md:68-83]()

### KTransformers Engine

KTransformers enables CPU deployment with optional AMX optimization for Intel processors.

```mermaid
graph TB
    subgraph "KTransformers Setup"
        GGUFPath["GGUF checkpoint<br/>/path/to/K2"]
        ConfigFiles["Configuration files<br/>All except .safetensors"]
        MainScript["ktransformers/server/main.py"]
    end
    
    subgraph "Basic Configuration"
        ModelPath["--model_path /path/to/K2"]
        GGUFPathParam["--gguf_path /path/to/K2"]
        CacheLen["--cache_lens 30000"]
    end
    
    subgraph "AMX Optimization"
        OptimizeConfig["--optimize_config_path<br/>optimize_rules/DeepSeek-V3-Chat-fp8-linear-ggml-experts-serve-amx.yaml"]
        AMXFeatures["Intel AMX acceleration"]
    end
    
    GGUFPath --> ConfigFiles
    ConfigFiles --> MainScript
    MainScript --> ModelPath
    MainScript --> GGUFPathParam
    MainScript --> CacheLen
    
    CacheLen --> OptimizeConfig
    OptimizeConfig --> AMXFeatures
```

Sources: [docs/deploy_guidance.md:85-96]()

### TensorRT-LLM Engine

TensorRT-LLM requires additional setup for multi-node deployment using MPI.

```mermaid
graph TB
    subgraph "TensorRT-LLM Multi-node Setup"
        MPIRun["mpirun launcher<br/>-np 16 -H HOST1:8,HOST2:8"]
        SSHSetup["Passwordless SSH<br/>Port 2233 configuration"]
        DockerNetwork["Host network mode<br/>--network host"]
    end
    
    subgraph "TensorRT Configuration"
        BackendConfig["--backend pytorch<br/>--tp_size 16 --ep_size 8"]
        BatchConfig["--max_batch_size 128<br/>--max_num_tokens 4096"]
        MemoryConfig["--kv_cache_free_gpu_memory_fraction 0.95"]
        ExtraConfig["--extra_llm_api_options<br/>extra-llm-api-config.yml"]
    end
    
    subgraph "CUDA Graph Configuration"
        CUDAGraph["cuda_graph_config:<br/>padding_enabled: true"]
        BatchSizes["batch_sizes: [1,2,4,8,16,32,64,128]"]
        AttentionDP["enable_attention_dp: true"]
    end
    
    MPIRun --> SSHSetup
    SSHSetup --> DockerNetwork
    DockerNetwork --> BackendConfig
    BackendConfig --> BatchConfig
    BatchConfig --> MemoryConfig
    MemoryConfig --> ExtraConfig
    
    ExtraConfig --> CUDAGraph
    CUDAGraph --> BatchSizes
    BatchSizes --> AttentionDP
```

Sources: [docs/deploy_guidance.md:98-190]()

## Model Configuration and Compatibility

### Model Type Configuration

Kimi K2 uses a specific model type identifier to enable optimizations in supported inference engines.

```mermaid
graph TB
    subgraph "Model Type Handling"
        ConfigJSON["config.json<br/>model_type field"]
        KimiK2Type["kimi_k2<br/>Optimized path"]
        DeepSeekV3Type["deepseek_v3<br/>Compatibility fallback"]
    end
    
    subgraph "Inference Engine Support"
        SupportedEngines["vLLM, SGLang<br/>Native kimi_k2 support"]
        UnsupportedEngines["Other frameworks<br/>Manual workaround needed"]
    end
    
    subgraph "Tool Calling Impact"
        NativeParser["--tool-call-parser kimi_k2<br/>Automatic parsing"]
        ManualParsing["Manual tool call parsing<br/>Custom implementation"]
    end
    
    ConfigJSON --> KimiK2Type
    ConfigJSON --> DeepSeekV3Type
    
    KimiK2Type --> SupportedEngines
    DeepSeekV3Type --> UnsupportedEngines
    
    SupportedEngines --> NativeParser
    UnsupportedEngines --> ManualParsing
```

Sources: [docs/deploy_guidance.md:192-197]()

### Tool Calling Configuration

Tool calling requires specific parser configuration across different engines:

| Engine | Parameter | Purpose |
|--------|-----------|---------|
| vLLM | `--tool-call-parser kimi_k2` | Native tool call parsing |
| vLLM | `--enable-auto-tool-choice` | Automatic tool selection |
| SGLang | `--tool-call-parser kimi_k2` | Native tool call parsing |
| TensorRT-LLM | Manual parsing | Custom implementation required |
| KTransformers | Manual parsing | Custom implementation required |

Sources: [docs/deploy_guidance.md:25-26](), [docs/deploy_guidance.md:31-32](), [docs/deploy_guidance.md:64]()

## Common Deployment Patterns

### Small Scale Deployment (≤16 GPUs)

```mermaid
graph LR
    subgraph "Single Node Setup"
        ModelCheckpoint["Model Checkpoint<br/>moonshotai/Kimi-K2-Instruct"]
        vLLMServer["vLLM Server<br/>--tensor-parallel-size 16"]
        APIEndpoint["API Endpoint<br/>:8000/v1/chat/completions"]
    end
    
    subgraph "Configuration"
        TensorParallel["Tensor Parallelism<br/>16 GPUs max"]
        ToolSupport["Tool Calling<br/>--enable-auto-tool-choice"]
        ModelName["Served Model<br/>kimi-k2"]
    end
    
    ModelCheckpoint --> vLLMServer
    vLLMServer --> APIEndpoint
    vLLMServer --> TensorParallel
    vLLMServer --> ToolSupport
    vLLMServer --> ModelName
```

### Large Scale Deployment (64+ GPUs)

```mermaid
graph TB
    subgraph "Multi-node Cluster"
        PrefillCluster["Prefill Cluster<br/>4 nodes × 8 GPUs"]
        DecodeCluster["Decode Cluster<br/>12 nodes × 8 GPUs"]
        LoadBalancer["Load Balancer<br/>Traffic routing"]
    end
    
    subgraph "Network Configuration"
        InfiniBand["InfiniBand<br/>--disaggregation-ib-device"]
        MasterIP["Master IP<br/>Coordination"]
        DistInit["Distributed Init<br/>--dist-init-addr"]
    end
    
    subgraph "Performance Tuning"
        BatchOverlap["--enable-two-batch-overlap"]
        ChunkedPrefill["--chunked-prefill-size 131072"]
        CUDAGraph["--cuda-graph-bs 480"]
    end
    
    PrefillCluster --> LoadBalancer
    DecodeCluster --> LoadBalancer
    
    PrefillCluster --> InfiniBand
    DecodeCluster --> InfiniBand
    InfiniBand --> MasterIP
    MasterIP --> DistInit
    
    PrefillCluster --> BatchOverlap
    PrefillCluster --> ChunkedPrefill
    DecodeCluster --> CUDAGraph
```

Sources: [docs/deploy_guidance.md:68-83]()

---

