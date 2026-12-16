<!-- source: DeepWiki mcp.deepwiki.com · repo google/gemma_pytorch · page 4 Usage & Inference · fetched 2026-11-26 -->

# Usage & Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [scripts/run.py](scripts/run.py)
- [scripts/run_multimodal.py](scripts/run_multimodal.py)
- [scripts/run_xla.py](scripts/run_xla.py)

</details>



This document provides technical guidance on using the Gemma PyTorch models for inference across different hardware targets and model capabilities. It covers text generation with standard PyTorch, accelerated inference with PyTorch/XLA, and multimodal inference with both text and image inputs.

For details about the model architecture itself, see [Model Architecture](#2). For deployment options, see [Deployment](#5).

## General Inference Workflow

All inference methods in the Gemma PyTorch implementation follow a similar overall pattern, with specific optimizations for different hardware targets and capabilities.

```mermaid
sequenceDiagram
    participant User
    participant Script as "Run Script"
    participant Config as "GemmaConfig"
    participant Model as "GemmaModel"
    participant Tokenizer
    
    User->>Script: Execute with arguments
    Script->>Config: get_model_config(variant)
    Config-->>Script: model_config
    
    Script->>Model: Initialize(model_config)
    Script->>Model: load_weights(ckpt_path)
    
    Script->>Tokenizer: Create tokenizer
    
    Script->>Tokenizer: encode(prompt)
    Tokenizer-->>Script: token_ids
    
    loop For each position in output_len
        Script->>Model: forward(input_tokens, kv_cache, etc.)
        Model-->>Script: next_token_id, updated_kv_cache
        Script->>Script: Update token_ids with next_token
    end
    
    Script->>Tokenizer: decode(generated_tokens)
    Tokenizer-->>Script: output_text
    Script->>User: Display generated text
```

Sources: [scripts/run.py:68-94](), [scripts/run_xla.py:52-202]()

## Text Generation with PyTorch

The standard PyTorch implementation provides inference capabilities for text-only models on both CPU and CUDA-enabled GPUs. This implementation is contained in the `scripts/run.py` file.

### PyTorch Inference Pipeline

```mermaid
graph TD
    subgraph "Natural Language Space"
        Prompt["Text Prompt"]
        GeneratedText["Generated Text Output"]
    end
    
    subgraph "Code Entity Space"
        RunPy["run.py"]
        Tokenizer["Tokenizer.encode()/.decode()"]
        GemmaConfig["config.get_model_config()"]
        ModelClass["GemmaForCausalLM"]
        GenerateMethod["model.generate()"]
        
        RunPy --> GemmaConfig
        RunPy --> ModelClass
        RunPy --> Tokenizer
        ModelClass --> GenerateMethod
    end
    
    Prompt --> RunPy
    RunPy --> GeneratedText
```

Sources: [scripts/run.py:68-94]()

### Usage Example

```bash
python scripts/run.py \
  --device=cpu \  # or cuda for GPU
  --ckpt=/path/to/checkpoint \
  --variant=7b \  # model size variant
  --output_len=20 \
  --prompt="The meaning of life is"
```

### Parameters

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `--ckpt` | str | Path to the checkpoint file | Required |
| `--variant` | str | Model variant (e.g., "1b", "2b", "7b", "9b", "27b") | "4b" |
| `--device` | str | Device to run on ("cpu" or "cuda") | "cpu" |
| `--output_len` | int | Length of generated output in tokens | 10 |
| `--seed` | int | Random seed for reproducibility | 12345 |
| `--quant` | bool | Whether to use int8 quantization | False |
| `--prompt` | str | Input prompt for generation | "What are large language models?" |

Sources: [scripts/run.py:26-35]()

### Implementation Details

The PyTorch implementation follows these key steps:

1. **Configuration Loading**: Loads model configuration using `config.get_model_config(variant)`
2. **Model Initialization**: Creates the model with `GemmaForCausalLM(model_config)`
3. **Weight Loading**: Loads the weights using `model.load_weights(ckpt_path)`
4. **Generation**: Calls the model's `generate` method which handles tokenization, inference, and detokenization

Sources: [scripts/run.py:68-94]()

## XLA Inference

The XLA implementation (`scripts/run_xla.py`) provides optimized inference for TPUs and XLA-compatible GPUs. It leverages PyTorch/XLA and model parallelism for efficient execution on these accelerators.

### XLA Inference Architecture

```mermaid
graph TD
    subgraph "Natural Language Space"
        Prompt["Text Prompt"]
        GeneratedText["Generated Text Output"]
    end
    
    subgraph "Code Entity Space"
        RunXLA["run_xla.py"]
        Tokenizer["Tokenizer"]
        GemmaConfig["GemmaConfig"]
        XLAModel["GemmaForCausalLM"]
        ModelParallel["xla_model_parallel"]
        KVCache["Key-Value Cache"]
        
        RunXLA --> GemmaConfig
        RunXLA --> XLAModel
        RunXLA --> Tokenizer
        RunXLA --> ModelParallel
        RunXLA --> KVCache
        
        subgraph "Model Parallelism"
            ParallelEmbed["ParallelEmbedding"]
            ColumnLinear["ColumnParallelLinear"]
            RowLinear["RowParallelLinear"]
            CommPrimitives["Communication Primitives"]
            
            ParallelEmbed --> CommPrimitives
            ColumnLinear --> CommPrimitives
            RowLinear --> CommPrimitives
        end
        
        ModelParallel --> ParallelEmbed
        ModelParallel --> ColumnLinear
        ModelParallel --> RowLinear
    end
    
    Prompt --> RunXLA
    RunXLA --> GeneratedText
```

Sources: [scripts/run_xla.py]()

### Usage Examples

**For TPU:**
```bash
docker run -t --rm \
    --shm-size 4gb \
    -e PJRT_DEVICE=TPU \
    -v ${CKPT_PATH}:/tmp/ckpt \
    ${DOCKER_URI} \
    python scripts/run_xla.py \
    --ckpt=/tmp/ckpt \
    --variant="${VARIANT}"
```

**For GPU with XLA:**
```bash
docker run -t --rm --privileged \
    --shm-size=16g --net=host --gpus all \
    -e USE_CUDA=1 \
    -e PJRT_DEVICE=CUDA \
    -v ${CKPT_PATH}:/tmp/ckpt \
    ${DOCKER_URI} \
    python scripts/run_xla.py \
    --ckpt=/tmp/ckpt \
    --variant="${VARIANT}"
```

### Parameters

The XLA script supports the same parameters as the standard PyTorch script:

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `--ckpt` | str | Path to the checkpoint file | Required |
| `--variant` | str | Model variant | "2b" |
| `--output_len` | int | Length of generated output | 4 |
| `--seed` | int | Random seed for reproducibility | 12345 |
| `--quant` | bool | Whether to use quantization | False |
| `--prompt` | str | Input prompt for generation | "The meaning of life is" |

Sources: [scripts/run_xla.py:255-264]()

### Key XLA Implementation Details

The XLA implementation has several important distinctions:

1. **Model Parallelism**: Uses the `xla_model_parallel` module to distribute model computation across multiple devices:
   ```python
   rank = xla_model_parallel.get_model_parallel_rank()
   world_size = xla_model_parallel.get_model_parallel_world_size()
   ```

2. **Explicit KV Cache Management**: Manually creates and manages the key-value caches:
   ```python
   kv_caches = []
   for _ in range(model_config.num_hidden_layers):
       k_cache = torch.zeros(...)
       v_cache = torch.zeros(...)
       kv_caches.append((k_cache, v_cache))
   ```

3. **XLA Computation Boundaries**: For TPU, explicitly marks computational steps:
   ```python
   if not USE_CUDA:
       xm.mark_step()
   ```

Sources: [scripts/run_xla.py:73-186]()

## Multimodal Inference

The multimodal implementation (`scripts/run_multimodal.py`) supports both text and image inputs for Gemma 3 multimodal models. This allows for tasks like image captioning, visual question answering, and multi-image reasoning.

### Multimodal Inference Architecture

```mermaid
graph TD
    subgraph "Natural Language & Visual Space"
        TextInput["Text Input"]
        ImageInput["Image Input"]
        GeneratedOutput["Generated Text Output"]
    end
    
    subgraph "Code Entity Space"
        RunMultimodal["run_multimodal.py"]
        GemmaConfig["config.get_model_config()"]
        Gemma3Model["Gemma3ForMultimodalLM"]
        ImageProcessing["Image Preprocessing"]
        SiglipVision["SiglipVisionModel"]
        
        RunMultimodal --> GemmaConfig
        RunMultimodal --> Gemma3Model
        
        subgraph "Multimodal Processing"
            ImageProcessing --> PanAndScan["pan_and_scan()"]
            PanAndScan --> SiglipPreproc["siglip_vision_preprocessor()"]
            SiglipPreproc --> SiglipVision
            SiglipVision --> ImageProjection["mm_input_projection"]
            ImageProjection --> EmbeddingNorm["mm_soft_embedding_norm"]
            EmbeddingNorm --> PopulateEmb["populate_image_embeddings"]
        end
        
        Gemma3Model --> ImageProcessing
    end
    
    TextInput --> RunMultimodal
    ImageInput --> RunMultimodal
    RunMultimodal --> GeneratedOutput
```

Sources: [scripts/run_multimodal.py]()

### Usage Example

```bash
python scripts/run_multimodal.py \
  --device=cuda \
  --ckpt=/path/to/checkpoint \
  --variant=4b \
  --output_len=20
```

### Parameters

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `--ckpt` | str | Path to the checkpoint file | Required |
| `--variant` | str | Model variant (e.g., "4b", "12b", "27b_v3") | "4b" |
| `--device` | str | Device to run on ("cpu" or "cuda") | "cpu" |
| `--output_len` | int | Length of generated output | 10 |
| `--seed` | int | Random seed for reproducibility | 12345 |
| `--quant` | bool | Whether to use quantization | False |

Sources: [scripts/run_multimodal.py:31-40]()

### Multimodal Input Examples

The multimodal script supports several input patterns:

1. **Text-only generation**:
   ```python
   result = model.generate(
       [
           [
               '<start_of_turn>user The capital of Italy is?<end_of_turn>\n<start_of_turn>model'
           ],
           # Multiple prompts can be batched
       ],
       device,
       output_len=_OUTPUT_LEN.value,
   )
   ```

2. **Single image with text**:
   ```python
   result = model.generate(
       [[
           '<start_of_turn>user\n',
           image['cow_in_beach'],  # PIL Image object
           'The name of the animal in the image is <end_of_turn>\n<start_of_turn>model',
       ]],
       device,
       output_len=_OUTPUT_LEN.value,
   )
   ```

3. **Multiple images with interleaved text**:
   ```python
   result = model.generate(
       [[
           '<start_of_turn>user\nThis image',
           image['lilly'],  # First PIL Image object
           'and this image',
           image['sunflower'],  # Second PIL Image object
           'are similar because? <end_of_turn>\n<start_of_turn>model',
       ]],
       device,
       output_len=_OUTPUT_LEN.value,
   )
   ```

Sources: [scripts/run_multimodal.py:122-193]()

## Available Model Variants

Gemma offers various model sizes and capabilities across three model families:

| Family | Variant | Parameters | Type | Supported Hardware |
|--------|---------|------------|------|-------------------|
| Gemma 3 | 1b | 1 billion | Text only | CPU, GPU, TPU |
| Gemma 3 | 4b | 4 billion | Multimodal | CPU, GPU, TPU |
| Gemma 3 | 12b | 12 billion | Multimodal | CPU, GPU, TPU |
| Gemma 3 | 27b_v3 | 27 billion | Multimodal | CPU, GPU, TPU |
| Gemma 2 | 2b-v2 | 2 billion | Text only | CPU, GPU, TPU |
| Gemma 2 | 9b | 9 billion | Text only | CPU, GPU, TPU |
| Gemma 2 | 27b | 27 billion | Text only | CPU, GPU, TPU |
| Gemma | 2b | 2 billion | Text only | CPU, GPU, TPU |
| Gemma | 7b | 7 billion | Text only | CPU, GPU, TPU |

Sources: [README.md:37-44]()

## Checkpoint Loading

All inference methods require a path to the model checkpoint. Checkpoints can be downloaded from:

- [Kaggle](https://www.kaggle.com/models/google/gemma-3/pyTorch)
- [Hugging Face Hub](https://huggingface.co/models?other=gemma_torch)

For programmatic downloading from Hugging Face:

```bash
huggingface-cli download google/gemma-3-4b-it-pytorch
```

Sources: [README.md:21-34]()

## Additional Options

### Quantization

All inference scripts support quantization with the `--quant` flag, which enables int8 quantization for reduced memory usage:

```bash
python scripts/run.py --quant --ckpt=/path/to/checkpoint
```

Sources: [scripts/run.py:34](), [scripts/run_xla.py:263](), [scripts/run_multimodal.py:40]()

---

