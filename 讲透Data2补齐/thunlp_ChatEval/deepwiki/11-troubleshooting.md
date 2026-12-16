<!-- source: DeepWiki mcp.deepwiki.com · repo thunlp/ChatEval · page 11 Troubleshooting · fetched 2026-11-22 -->

# Troubleshooting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FastChat/docs/awq.md](FastChat/docs/awq.md)
- [FastChat/docs/gptq.md](FastChat/docs/gptq.md)
- [FastChat/docs/langchain_integration.md](FastChat/docs/langchain_integration.md)
- [FastChat/docs/vicuna_weights_version.md](FastChat/docs/vicuna_weights_version.md)

</details>



This document provides a comprehensive guide to diagnosing and resolving common issues in FastChat. It covers general troubleshooting approaches, diagnostic procedures, and quick fixes for frequently encountered problems.

For detailed information about specific issue categories, see:
- [Model Loading Issues](#11.1) - Tokenizer errors, weight compatibility, memory issues
- [API and Integration Issues](#11.2) - OpenAI API compatibility, LangChain integration problems
- [Performance Issues](#11.3) - OOM errors, slow inference, optimization strategies

## General Troubleshooting Approach

When encountering issues with FastChat, follow this systematic diagnostic process:

### 1. Identify the Component

FastChat consists of several independent components that communicate via HTTP/RPC. Issues typically originate in one of these components:

| Component | Module Path | Default Port | Common Issues |
|-----------|------------|--------------|---------------|
| Controller | `fastchat.serve.controller` | 21001 | Worker registration failures, routing errors |
| Model Worker | `fastchat.serve.model_worker` | 21002 | Model loading errors, OOM, inference failures |
| vLLM Worker | `fastchat.serve.vllm_worker` | 21002 | Installation issues, quantization errors |
| OpenAI API Server | `fastchat.serve.openai_api_server` | 8000 | Compatibility issues, request formatting |
| Gradio Web Server | `fastchat.serve.gradio_web_server` | 7860 | UI rendering, connection failures |
| CLI | `fastchat.serve.cli` | N/A | Model path errors, tokenizer issues |

### 2. Check Version Compatibility

Version mismatches are a common source of errors:

```bash
# Check FastChat version
python -m fastchat.serve.cli --version

# Verify transformers compatibility
pip show transformers

# Check CUDA/PyTorch compatibility
python -c "import torch; print(torch.cuda.is_available()); print(torch.version.cuda)"
```

**Compatibility Requirements:**
- Vicuna v1.1+ requires `transformers>=4.28.0` and `fschat>=0.2.0`
- Vicuna v1.5 requires `fschat>=0.2.21`
- GPTQ requires specific branch: `fastest-inference-4bit` (Linux) or `old-cuda` (Windows)
- AWQ requires Python 3.10+ and specific CUDA kernel installation

Sources: [FastChat/docs/vicuna_weights_version.md:58-59](), [FastChat/docs/gptq.md:5-6](), [FastChat/docs/awq.md:9-10]()

### 3. Enable Verbose Logging

Most FastChat components support debug logging:

```bash
# Enable debug logging for model worker
python -m fastchat.serve.model_worker \
    --model-path /path/to/model \
    --log-level debug

# Check controller logs
python -m fastchat.serve.controller --log-level debug
```

## Diagnostic Flow Diagram

```mermaid
flowchart TD
    Error["Error Encountered"]
    
    Error --> Identify{"Identify Component"}
    
    Identify -->|"Model loading fails"| ModelWorker["Model Worker Issue"]
    Identify -->|"API request fails"| APIServer["OpenAI API Server Issue"]
    Identify -->|"Worker not registered"| Controller["Controller Issue"]
    Identify -->|"Integration error"| Integration["External Integration Issue"]
    
    ModelWorker --> CheckModel{"Check Model"}
    CheckModel -->|"Tokenizer error"| TokenizerFix["Fix: fastchat/model/model_adapter.py<br/>Verify special_tokens_map.json"]
    CheckModel -->|"OOM error"| OOMFix["Fix: Reduce batch size<br/>Use quantization (GPTQ/AWQ)<br/>See page 11.3"]
    CheckModel -->|"Weight incompatibility"| WeightFix["Fix: Verify transformers version<br/>Redo weight conversion<br/>See page 11.1"]
    
    APIServer --> CheckAPI{"Check API"}
    CheckAPI -->|"OpenAI SDK error"| SDKFix["Fix: Set OPENAI_API_BASE<br/>Set OPENAI_API_KEY=EMPTY<br/>See page 11.2"]
    CheckAPI -->|"LangChain error"| LangChainFix["Fix: Export environment vars<br/>fastchat.serve.openai_api_server<br/>See page 9.1"]
    
    Controller --> CheckReg{"Check Registration"}
    CheckReg -->|"Worker not visible"| RegFix["Fix: Verify controller URL<br/>Check network connectivity<br/>Restart worker"]
    
    Integration --> CheckEnv{"Check Environment"}
    CheckEnv -->|"Embedding OOM"| EmbedFix["Fix: Export FASTCHAT_WORKER_API_EMBEDDING_BATCH_SIZE=1"]
    CheckEnv -->|"Quantization error"| QuantFix["Fix: Install GPTQ/AWQ kernels<br/>Verify CUDA version<br/>See page 4.4"]
    
    style Error fill:#f9f9f9,stroke:#333,stroke-width:2px
    style ModelWorker fill:#f9f9f9,stroke:#333,stroke-width:2px
    style APIServer fill:#f9f9f9,stroke:#333,stroke-width:2px
    style Controller fill:#f9f9f9,stroke:#333,stroke-width:2px
    style Integration fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Diagnostic Flow for FastChat Issues**

This diagram maps common error symptoms to their likely components and resolution paths. Each terminal node references the specific code module or configuration that needs attention.

Sources: [FastChat/docs/langchain_integration.md:47-53](), [FastChat/docs/vicuna_weights_version.md:90-97]()

## Component Communication Architecture

Understanding how components communicate helps isolate network and registration issues:

```mermaid
graph TB
    subgraph "Client Layer"
        CLI["fastchat.serve.cli<br/>Direct model interaction"]
        WebUI["fastchat.serve.gradio_web_server<br/>Port: 7860"]
        APIClient["External API Clients<br/>openai-python SDK"]
    end
    
    subgraph "Service Layer"
        Controller["fastchat.serve.controller<br/>Port: 21001<br/>Worker Registry"]
        APIServer["fastchat.serve.openai_api_server<br/>Port: 8000<br/>RESTful API"]
    end
    
    subgraph "Worker Layer"
        StandardWorker["fastchat.serve.model_worker<br/>Port: 21002<br/>Standard inference"]
        VLLMWorker["fastchat.serve.vllm_worker<br/>Port: 21002<br/>vLLM engine"]
        MultiWorker["fastchat.serve.multi_model_worker<br/>Port: 21002<br/>PEFT models"]
    end
    
    subgraph "Model Layer"
        ModelAdapter["fastchat.model.model_adapter<br/>Model loading & inference"]
        Tokenizer["transformers.AutoTokenizer<br/>special_tokens_map.json<br/>tokenizer_config.json"]
        Weights["Model Weights<br/>FP16/GPTQ/AWQ"]
    end
    
    CLI -.->|"Direct load"| ModelAdapter
    WebUI -->|"HTTP to :21001"| Controller
    APIClient -->|"HTTP to :8000"| APIServer
    APIServer -->|"HTTP to :21001"| Controller
    
    Controller -->|"RPC"| StandardWorker
    Controller -->|"RPC"| VLLMWorker
    Controller -->|"RPC"| MultiWorker
    
    StandardWorker -->|"Registers at startup"| Controller
    VLLMWorker -->|"Registers at startup"| Controller
    MultiWorker -->|"Registers at startup"| Controller
    
    StandardWorker --> ModelAdapter
    VLLMWorker --> ModelAdapter
    MultiWorker --> ModelAdapter
    
    ModelAdapter --> Tokenizer
    ModelAdapter --> Weights
    
    ErrorBox1["Common Error Point 1:<br/>Worker registration fails<br/>Check: controller URL, network"]
    ErrorBox2["Common Error Point 2:<br/>Tokenizer errors<br/>Check: special_tokens_map.json"]
    ErrorBox3["Common Error Point 3:<br/>OOM during model load<br/>Check: GPU memory, quantization"]
    ErrorBox4["Common Error Point 4:<br/>API incompatibility<br/>Check: OPENAI_API_BASE env var"]
    
    Controller -.->|"Troubleshoot"| ErrorBox1
    Tokenizer -.->|"Troubleshoot"| ErrorBox2
    Weights -.->|"Troubleshoot"| ErrorBox3
    APIServer -.->|"Troubleshoot"| ErrorBox4
    
    style ErrorBox1 fill:#f9f9f9,stroke:#333,stroke-width:1px
    style ErrorBox2 fill:#f9f9f9,stroke:#333,stroke-width:1px
    style ErrorBox3 fill:#f9f9f9,stroke:#333,stroke-width:1px
    style ErrorBox4 fill:#f9f9f9,stroke:#333,stroke-width:1px
```

**FastChat Component Communication and Error Points**

This diagram shows the full communication path from clients to models, highlighting the four most common error points with their associated code entities. Use this to trace where requests fail in your setup.

Sources: [FastChat/docs/langchain_integration.md:10-29](), [FastChat/docs/vicuna_weights_version.md:90-97]()

## Quick Reference: Common Error Patterns

### Environment Variable Issues

FastChat relies on several environment variables for configuration:

| Variable | Purpose | Common Issue | Fix |
|----------|---------|--------------|-----|
| `OPENAI_API_BASE` | API endpoint URL | Not set, causing SDK to hit OpenAI | `export OPENAI_API_BASE=http://localhost:8000/v1` |
| `OPENAI_API_KEY` | API authentication | Using real key instead of placeholder | `export OPENAI_API_KEY=EMPTY` |
| `FASTCHAT_WORKER_API_EMBEDDING_BATCH_SIZE` | Embedding batch size | OOM during embedding generation | `export FASTCHAT_WORKER_API_EMBEDDING_BATCH_SIZE=1` |
| `CUDA_VISIBLE_DEVICES` | GPU selection | Wrong GPU or multi-GPU issues | `export CUDA_VISIBLE_DEVICES=0` |

Sources: [FastChat/docs/langchain_integration.md:31-53]()

### Command-Line Flag Issues

Common mistakes with command-line arguments:

| Component | Flag | Common Error | Correct Usage |
|-----------|------|--------------|---------------|
| Model Worker | `--model-path` | Invalid path or missing model | Use full path or HF repo name: `lmsys/vicuna-7b-v1.5` |
| GPTQ Worker | `--gptq-wbits`, `--gptq-groupsize` | Missing quantization flags | Both required: `--gptq-wbits 4 --gptq-groupsize 128` |
| AWQ Worker | `--awq-wbits`, `--awq-groupsize` | Missing quantization flags | Both required: `--awq-wbits 4 --awq-groupsize 128` |
| vLLM Worker | `--worker-class` | Not specified for vLLM | `python -m fastchat.serve.vllm_worker` (not model_worker) |

Sources: [FastChat/docs/gptq.md:22-28](), [FastChat/docs/awq.md:32-36]()

### File Location Issues

Critical files that must be present in model directories:

| File | Required For | Location | Troubleshooting |
|------|--------------|----------|-----------------|
| `special_tokens_map.json` | Tokenization | Model root directory | Copy from [HF repo](https://huggingface.co/lmsys/vicuna-13b-delta-v0/blob/main/special_tokens_map.json) if missing |
| `tokenizer_config.json` | Tokenization | Model root directory | Copy from [HF repo](https://huggingface.co/lmsys/vicuna-13b-delta-v0/tree/main) if missing |
| `config.json` | Model loading | Model root directory | Generated by transformers; redo conversion if missing |
| `*.safetensors` or `*.bin` | Model weights | Model root directory | Ensure weights are downloaded completely |

Sources: [FastChat/docs/vicuna_weights_version.md:90-97]()

## System Health Checks

Use these commands to verify your FastChat installation is healthy:

### 1. Check Controller Health

```bash
# Start controller
python -m fastchat.serve.controller

# In another terminal, check if controller is responding
curl http://localhost:21001/test_connection

# List registered workers
curl http://localhost:21001/list_models
```

### 2. Verify Worker Registration

```bash
# Start a worker
python -m fastchat.serve.model_worker \
    --model-path lmsys/vicuna-7b-v1.5 \
    --controller-address http://localhost:21001

# Check controller logs for registration message
# Should see: "Register a new worker: http://localhost:21002"
```

### 3. Test API Server Connectivity

```bash
# Start API server
python -m fastchat.serve.openai_api_server \
    --host localhost \
    --port 8000

# Test chat completion endpoint
curl http://localhost:8000/v1/chat/completions \
    -H "Content-Type: application/json" \
    -d '{
        "model": "vicuna-7b-v1.5",
        "messages": [{"role": "user", "content": "Hello"}]
    }'
```

Sources: [FastChat/docs/langchain_integration.md:10-29]()

## Installation-Specific Issues

### GPTQ Setup Issues

The GPTQ installation requires specific branches and CUDA compilation:

```bash
# Verify correct branch is checked out
cd repositories/GPTQ-for-LLaMa
git branch
# Should show: * fastest-inference-4bit (Linux)
# or: * old-cuda (Windows)

# Verify CUDA kernel installation
python -c "import quant_cuda"
# If ImportError, reinstall kernels:
python setup_cuda.py install
```

**Common GPTQ Errors:**
- `ModuleNotFoundError: No module named 'quant_cuda'` → CUDA kernels not installed
- Wrong branch → Performance degradation or compatibility issues
- Missing `texttable` package → Install with `pip install texttable`

Sources: [FastChat/docs/gptq.md:8-20]()

### AWQ Setup Issues

AWQ requires Python 3.10+ and proper kernel compilation:

```bash
# Verify Python version
python --version
# Should be 3.10 or higher

# Verify AWQ package installation
python -c "import awq"

# Verify CUDA kernels
cd repositories/llm-awq/awq/kernels
python setup.py install

# Test AWQ inference
python -c "from awq import AutoAWQForCausalLM; print('AWQ OK')"
```

**Common AWQ Errors:**
- Python version < 3.10 → AWQ requires Python 3.10+
- CUDA kernel compilation fails → Check CUDA toolkit version
- Missing git-lfs → Install with `apt-get install git-lfs` or `brew install git-lfs`

Sources: [FastChat/docs/awq.md:5-21]()

## Error Code Reference

### HTTP Status Codes from API Server

| Status Code | Meaning | Common Cause | Solution |
|-------------|---------|--------------|----------|
| 400 | Bad Request | Invalid request format | Check JSON formatting, required fields |
| 404 | Not Found | Model not registered | Verify worker is running and registered |
| 500 | Internal Server Error | Model inference failure | Check worker logs for OOM or CUDA errors |
| 50002 | Custom: Network Error | OOM during inference | Reduce batch size, use quantization (see [#11.3](#11.3)) |

### Common Python Exceptions

| Exception | Module | Common Cause | Solution |
|-----------|--------|--------------|----------|
| `OSError: Unable to load weights` | `transformers` | Missing or corrupt weight files | Re-download model weights |
| `RuntimeError: CUDA out of memory` | `torch` | GPU memory exhausted | See [Performance Issues](#11.3) |
| `ValueError: Tokenizer class not found` | `transformers` | Missing tokenizer files | Copy `special_tokens_map.json` and `tokenizer_config.json` |
| `ConnectionError` | `requests` | Controller not reachable | Verify controller is running on correct port |
| `ImportError: No module named 'quant_cuda'` | `fastchat` | GPTQ kernels not compiled | Run `python setup_cuda.py install` in GPTQ directory |

Sources: [FastChat/docs/langchain_integration.md:49-51](), [FastChat/docs/vicuna_weights_version.md:90-97]()

## Debugging Workflow

Follow this workflow when troubleshooting complex issues:

1. **Isolate the component**: Test each component independently
   ```bash
   # Test CLI directly (bypasses controller/API server)
   python -m fastchat.serve.cli --model-path lmsys/vicuna-7b-v1.5
   ```

2. **Verify model loading**: Ensure the model loads without serving infrastructure
   ```python
   from fastchat.model.model_adapter import load_model
   model, tokenizer = load_model("/path/to/model")
   print("Model loaded successfully")
   ```

3. **Test worker registration**: Start controller and worker, verify connection
   ```bash
   # Terminal 1
   python -m fastchat.serve.controller --log-level debug
   
   # Terminal 2
   python -m fastchat.serve.model_worker \
       --model-path lmsys/vicuna-7b-v1.5 \
       --log-level debug
   ```

4. **Validate API endpoint**: Test the API server separately
   ```bash
   # Terminal 3
   python -m fastchat.serve.openai_api_server \
       --host localhost \
       --port 8000 \
       --log-level debug
   ```

5. **Check logs systematically**: Each component logs to stdout; search for:
   - `ERROR` messages
   - `CUDA out of memory`
   - `Connection refused`
   - `Model not found`
   - `Tokenizer` related errors

## Getting Help

When reporting issues:

1. **Provide version information**:
   ```bash
   pip show fschat transformers torch
   python -c "import torch; print(torch.version.cuda)"
   ```

2. **Include exact error messages**: Copy the full stack trace

3. **Specify your setup**:
   - Model name and version
   - Hardware (GPU model, VRAM, RAM)
   - Quantization method (if applicable)
   - Worker type (standard/vLLM/multi-model)

4. **Share command used**: Include the exact command that caused the error

5. **Check existing issues**: Search the [GitHub issues](https://github.com/lm-sys/FastChat/issues) for similar problems

## Next Steps

For detailed troubleshooting of specific categories:
- **Model loading problems** → See [Model Loading Issues](#11.1)
- **API integration failures** → See [API and Integration Issues](#11.2)
- **Performance and memory issues** → See [Performance Issues](#11.3)

For proactive optimization, see [Production Best Practices](#7.3) for deployment guidelines.

Sources: [FastChat/docs/langchain_integration.md](), [FastChat/docs/gptq.md](), [FastChat/docs/awq.md](), [FastChat/docs/vicuna_weights_version.md]()

---

