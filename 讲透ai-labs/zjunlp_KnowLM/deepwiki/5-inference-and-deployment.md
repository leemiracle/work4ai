<!-- source: DeepWiki mcp.deepwiki.com · repo zjunlp/KnowLM · page 5 Inference and Deployment · fetched 2026-11-19 -->

# Inference and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [inference/README.md](inference/README.md)
- [inference/README_EN.md](inference/README_EN.md)
- [tools/export_hf_checkpoint.py](tools/export_hf_checkpoint.py)

</details>



This page documents the various methods for inferencing with and deploying KnowLM models. It covers command-line interfaces, web-based interfaces, and optimized vLLM serving for production environments. For information about the training pipeline, see [Training Pipeline](#4).

## Overview

KnowLM supports multiple inference and deployment methods to accommodate different use cases, from single-user experimentation to production-scale deployments. The framework provides flexibility in how models are loaded, accessed, and optimized for inference.

```mermaid
flowchart TD
    subgraph "Inference Methods"
        CLI["Command-line Interface"]
        Web["Web Interface"]
        VLLM["vLLM API Server"]
    end
    
    subgraph "Model Types"
        Base["Base Models<br>e.g., knowlm-13b-base"]
        FT["Fine-tuned Models<br>e.g., knowlm-13b-zhixi"]
        Lora["LoRA Models<br>e.g., knowlm-13b-ie"]
    end
    
    subgraph "Hardware Configurations"
        Single["Single GPU"]
        Multi["Multi-GPU<br>--multi_gpu"]
        Tensor["Tensor Parallelism<br>--tensor-parallel-size"]
    end
    
    Base --> CLI
    FT --> CLI
    Lora --> CLI
    
    Base --> Web
    FT --> Web
    Lora --> Web
    
    Base --> VLLM
    FT --> VLLM
    Lora --> |"Requires merging<br>with base model"| VLLM
    
    CLI --> Single
    CLI --> Multi
    Web --> Single
    Web --> Multi
    VLLM --> Single
    VLLM --> Tensor
```

Sources: [README.md:160-248]()

## Command-line Inference

The command-line interface provides a simple way to interact with KnowLM models directly from the terminal. This approach is suitable for quick testing and batch processing scenarios.

### For Base and Fine-tuned Models

For base models (e.g., `knowlm-13b-base-v1.0`) or fully fine-tuned models, use the `generate_finetune.py` script:

```bash
# Interactive mode
python examples/generate_finetune.py --base_model zjunlp/knowlm-13b-base-v1.0 --interactive

# Multi-GPU mode
CUDA_VISIBLE_DEVICES=0,1,2 python examples/generate_finetune.py --base_model zjunlp/knowlm-13b-base-v1.0 --interactive --multi_gpu
```

### For LoRA Models

For LoRA models (e.g., `knowlm-13b-zhixi` or `knowlm-13b-ie`), use the `generate_lora.py` script:

```bash
# Run with specific case types
python examples/generate_lora.py --base_model zjunlp/knowlm-13b-zhixi --run_ie_cases
python examples/generate_lora.py --base_model zjunlp/knowlm-13b-zhixi --run_general_cases
```

Sources: [README.md:134-157](), [README.md:163-178]()

## Web Interface

The web interface provides a more user-friendly way to interact with KnowLM models, offering graphical controls to adjust generation parameters and visualize outputs.

```mermaid
flowchart LR
    subgraph "Web Interface Components"
        UI["Gradio UI"]
        ModelLoader["Model Loader"]
        Params["Generation Parameters<br>- temperature<br>- top_k<br>- top_p<br>- max_length"]
        Output["Text Output"]
    end
    
    User["User"] --> |"Input text"| UI
    UI --> |"Load model"| ModelLoader
    ModelLoader --> |"Configure"| Params
    Params --> |"Generate text"| Output
    Output --> UI
    UI --> User
```

### For Base and Fine-tuned Models

For base or fully fine-tuned models, use the `generate_finetune_web.py` script:

```bash
# Single GPU
python examples/generate_finetune_web.py --base_model zjunlp/knowlm-13b-base-v1.0

# Multi-GPU
CUDA_VISIBLE_DEVICES=0,1,2 python examples/generate_finetune_web.py --base_model zjunlp/knowlm-13b-base-v1.0 --multi_gpu
```

### For LoRA Models

For LoRA models, use the `generate_lora_web.py` script:

```bash
# Single GPU
python examples/generate_lora_web.py --base_model zjunlp/knowlm-13b-zhixi

# Multi-GPU
CUDA_VISIBLE_DEVICES=0,1,2 python examples/generate_lora_web.py --base_model zjunlp/knowlm-13b-zhixi --multi_gpu
```

The web interface provides input fields for both "instruction" (required) and "input" (optional), along with adjustable generation parameters for controlling output quality and diversity.

Sources: [README.md:180-216]()

### Generation Parameter Guidelines

Depending on your task requirements, different generation parameters may be optimal:

1. For creative tasks:
   - Higher `temperature` (e.g., 0.7-1.0)
   - Higher `top_p` (e.g., 0.9-1.0)
   - Higher `top_k` (e.g., 50-100)

2. For information extraction and factual tasks:
   - Lower `temperature` (e.g., 0.1-0.5)
   - Lower `top_p` (e.g., 0.7-0.9)
   - Consider using beam search with moderate `num_beam` (e.g., 4-8)

Sources: [README.md:220-224]()

## vLLM Serving

vLLM is an optimized serving framework for large language models that significantly improves inference throughput and reduces latency. KnowLM integrates vLLM to provide an efficient API service for production environments.

```mermaid
flowchart TD
    subgraph "vLLM Architecture"
        API["HTTP API Server<br>launch_vllm.py"]
        Engine["vLLM Engine"]
        Cache["Paged KV Cache"]
        BlockManager["Block Manager"]
        Workers["GPU Worker(s)"]
    end
    
    subgraph "Client Interactions"
        Client["HTTP Client"]
        Request["JSON Request<br>{instruction, input, parameters}"]
        Response["JSON Response<br>{generated_text, num_tokens, error}"]
    end
    
    Client --> |"POST /generate"| Request
    Request --> API
    API --> Engine
    Engine --> Cache
    Engine --> BlockManager
    BlockManager --> Workers
    Workers --> Engine
    Engine --> Response
    Response --> Client
```

Sources: [inference/README.md:1-22](), [inference/README_EN.md:1-22](), [README.md:226-258]()

### Setup Requirements

1. Install vLLM (currently supporting version 0.1.2):
   ```bash
   pip install vllm==0.1.2
   ```

2. For LoRA models, merge the base model and LoRA weights:
   ```bash
   python tools/export_hf_checkpoint.py \
       --base_model data/zhixi-13b \
       --lora_model data/zhixi-13b-lora \
       --output_dir data/zhixi-13b-merged
   ```

Sources: [inference/README.md:6-17](), [inference/README_EN.md:6-17](), [tools/export_hf_checkpoint.py:10-55]()

### Launching vLLM API Server

Launch the vLLM API server with the following command:

```bash
CUDA_VISIBLE_DEVICES=1,2 python inference/launch_vllm.py \
    --port 8090 \
    --model data/zhixi-13B \
    --use-np-weights \
    --max-num-batched-tokens 8000 \
    --dtype half \
    --tensor-parallel-size 2 \
    --template_path finetune/lora/templates/alpaca.json
```

Key parameters:
- `--port`: The HTTP port for the API server
- `--model`: Path to the model weights
- `--max-num-batched-tokens`: Controls batch processing capacity
- `--tensor-parallel-size`: Number of GPUs for tensor parallelism
- `--template_path`: Path to prompt template configuration

Sources: [inference/README.md:20-36](), [inference/README_EN.md:19-36](), [README.md:230-240]()

### Using the API

Once the server is running, you can interact with it using HTTP requests:

```bash
curl -X POST "http://127.0.0.1:8090/generate" \
  -H 'Content-Type: application/json' \
  -d '{"instruction": "你好", "input": "", "parameters": {"top_p": 0.7, "max_tokens": 256}}'
```

The API will respond with a JSON object containing the generated text:

```json
{
  "generated_text":"你好，很高兴见到你。我是一个人工智能助手，可以帮助你解决问题和提供信息。有什么我可以帮助你的吗？</s>",
  "num_output_tokens_cf":65,
  "error":null
}
```

Sources: [README.md:242-258]()

## Multi-GPU Inference Strategies

KnowLM supports multiple strategies for utilizing multiple GPUs during inference, which can be crucial for large models or high-throughput requirements.

```mermaid
flowchart LR
    subgraph "Multi-GPU Strategies"
        MGLOAD["Multi-GPU Loading<br>--multi_gpu"]
        TP["Tensor Parallelism<br>--tensor-parallel-size"]
    end
    
    subgraph "Usage Scenarios"
        SingleGPUMem["Single GPU<br>Memory Insufficient"]
        HighThroughput["High Throughput<br>Requirements"]
    end
    
    SingleGPUMem --> MGLOAD
    HighThroughput --> TP
    
    MGLOAD --> |"Command-line<br>Web Interface"| CLI_WEB["generate_finetune.py<br>generate_lora_web.py"]
    TP --> |"vLLM"| VLLM_API["launch_vllm.py"]
```

### Multi-GPU Loading

When a single GPU lacks sufficient memory to load the entire model, you can distribute the model across multiple GPUs:

```bash
# Command-line with multi-GPU loading
CUDA_VISIBLE_DEVICES=0,1,2 python examples/generate_finetune.py --base_model zjunlp/knowlm-13b-base-v1.0 --interactive --multi_gpu --allocate [10,10,10]

# Web interface with multi-GPU loading
CUDA_VISIBLE_DEVICES=0,1,2 python examples/generate_lora_web.py --base_model zjunlp/knowlm-13b-zhixi --multi_gpu --allocate [10,10,10]
```

The optional `--allocate` parameter specifies GPU memory allocation in GB.

### Tensor Parallelism with vLLM

For production deployments requiring high throughput, vLLM supports tensor parallelism:

```bash
# vLLM with tensor parallelism across 2 GPUs
CUDA_VISIBLE_DEVICES=1,2 python inference/launch_vllm.py \
    --model data/zhixi-13B \
    --tensor-parallel-size 2 \
    --port 8090
```

Setting `--tensor-parallel-size 1` disables tensor parallelism and runs on a single GPU.

Sources: [README.md:175-178](), [README.md:188-191](), [README.md:207-209](), [inference/README.md:20-22](), [inference/README_EN.md:20-22]()

## Table of Inference Methods and Their Capabilities

| Method | Script | Model Types | Multi-GPU Support | Use Cases |
|--------|--------|-------------|-------------------|-----------|
| Command-line (Interactive) | `generate_finetune.py` | Base, Fine-tuned | ✅ (`--multi_gpu`) | Quick testing, Batch processing |
| Command-line (Batch) | `generate_lora.py` | LoRA | ✅ (`--multi_gpu`) | Batch testing, Custom cases |
| Web Interface (Base) | `generate_finetune_web.py` | Base, Fine-tuned | ✅ (`--multi_gpu`) | Interactive exploration |
| Web Interface (LoRA) | `generate_lora_web.py` | LoRA | ✅ (`--multi_gpu`) | Interactive exploration |
| vLLM API Server | `launch_vllm.py` | All (LoRA requires merging) | ✅ (Tensor Parallelism) | Production deployment, High throughput |

Sources: [README.md:134-258]()

## Information Extraction Prompting

For specialized tasks like information extraction, KnowLM provides optimized prompting templates. When using the command-line or web interfaces, follow these guidelines:

1. For information extraction tasks, enter the instruction in the `instruction` field and the text to be processed in the `input` field.
2. Use the provided templates in `examples/ie_prompt.py` for tasks like named entity recognition (NER), relation extraction (RE), and event extraction (EE).
3. For best results with information extraction, use lower temperature and top-p values.

Sample prompting patterns are available in the [Information Extraction Prompt](#1.3) section of the documentation.

Sources: [README.md:216-217](), [README.md:260-264]()

## Lightweight Deployment with llama.cpp

For environments with limited GPU resources, KnowLM models can be quantized and deployed using llama.cpp:

1. Download the model:
   ```bash
   python tools/download.py --specify --download_path ./your/path --repo_name zjunlp/knowlm-13b-zhixi
   ```

2. Follow the llama.cpp documentation to quantize and run the model with reduced precision.

This approach enables deployment on consumer-grade hardware or in environments with limited computational resources.

Sources: [README.md:266-273]()

## Troubleshooting and FAQ

When encountering issues with model deployment or inference, consider the following:

1. **Memory errors**: Try using multi-GPU loading or reduce batch sizes.
2. **Generation quality issues**: Adjust generation parameters based on task requirements.
3. **vLLM compatibility**: Ensure you're using the supported vLLM version (0.1.2).
4. **Model merging**: For LoRA models with vLLM, verify that models are properly merged.

For additional assistance, refer to the [FAQ](#6) section or submit an issue on the GitHub repository.

Sources: [README.md:31]()

---

