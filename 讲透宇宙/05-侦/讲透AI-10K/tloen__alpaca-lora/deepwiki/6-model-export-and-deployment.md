<!-- source: DeepWiki mcp.deepwiki.com · repo tloen/alpaca-lora · page 6 Model Export and Deployment · fetched 2026-11-19 -->

# Model Export and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [export_hf_checkpoint.py](export_hf_checkpoint.py)
- [export_state_dict_checkpoint.py](export_state_dict_checkpoint.py)

</details>



This document outlines the methods for exporting and deploying Alpaca-LoRA trained models. Once you've fine-tuned a model using the LoRA technique, you'll need to prepare it for deployment. This page explains how to export models into different formats and deploy them using Docker or integrate them with external systems.

For information about the training process itself, see [Training Pipeline](#4). For details on using the model for inference, see [Inference Pipeline](#5).

## Export Overview

Alpaca-LoRA provides two primary methods for exporting fine-tuned models:

1. **Hugging Face Format Export**: Creates a model that can be directly loaded by the Hugging Face Transformers library
2. **PyTorch State Dict Export**: Creates a checkpoint compatible with projects like llama.cpp or alpaca.cpp

These export paths are essential for transitioning from the training phase to deployment.

```mermaid
flowchart TD
    A["LoRA Weights
    (trained adapter)"] --> B{"Export Type"}
    B -->|"HF Format"| C["export_hf_checkpoint.py"]
    B -->|"PyTorch State Dict"| D["export_state_dict_checkpoint.py"]
    
    C --> E["Hugging Face Model
    (.bin + config files)"]
    D --> F["PyTorch Checkpoint
    (consolidated.00.pth)"]
    
    E --> G["HF-compatible Systems"]
    E --> H["Model Sharing
    (Hugging Face Hub)"]
    F --> I["C++ Inference
    (llama.cpp, alpaca.cpp)"]
    F --> J["Custom Python
    Applications"]
    
    A --> K["Direct Use in
    generate.py"]
    K --> L["Local Gradio
    Interface"]
    
    L --> M["Docker Container"]
```

Sources: [README.md:94-100](), [export_hf_checkpoint.py](), [export_state_dict_checkpoint.py]()

## Exporting to Hugging Face Format

The `export_hf_checkpoint.py` script merges the LoRA adapter weights with the base model and saves the result in Hugging Face's format. This is useful when you want to:

- Share your model on the Hugging Face Hub
- Use the model with standard Hugging Face tools and pipelines
- Deploy using Hugging Face's inference API

### Export Process

```mermaid
sequenceDiagram
    participant Base as "Base LLaMA Model"
    participant LoRA as "LoRA Adapter Weights"
    participant Script as "export_hf_checkpoint.py"
    participant HF as "HF Checkpoint"
    
    Script->>Base: Load base model
    Script->>LoRA: Load LoRA weights
    Script->>Script: Merge weights
    Note over Script: lora_model.merge_and_unload()
    Script->>Script: Remove LoRA-specific keys
    Script->>HF: Save as HF checkpoint
    Note over HF: ./hf_ckpt directory
```

### Using the Export Script

To use the script:

1. Set the environment variable for the base model:
   ```bash
   export BASE_MODEL=decapoda-research/llama-7b-hf
   ```

2. Run the export script:
   ```bash
   python export_hf_checkpoint.py
   ```

The script will:
- Load the base model in FP16 precision
- Load the LoRA weights from "tloen/alpaca-lora-7b"
- Merge the weights using PEFT's `merge_and_unload()` method
- Save the merged model to the "./hf_ckpt" directory

The key transformation happens in these lines:

```python
# Merge the LoRA weights with the base model
lora_model = lora_model.merge_and_unload()

# Prepare the state dictionary for export
deloreanized_sd = {
    k.replace("base_model.model.", ""): v
    for k, v in lora_model_sd.items()
    if "lora" not in k
}
```

Sources: [export_hf_checkpoint.py:38-51]()

## Exporting to PyTorch State Dict

The `export_state_dict_checkpoint.py` script exports the model to a PyTorch state dictionary format that's compatible with external inference engines like llama.cpp. This format is useful for:

- Running inference in C++ environments
- Deploying on constrained hardware
- Custom integrations with systems that don't support Hugging Face models directly

### Export Process

```mermaid
sequenceDiagram
    participant Base as "Base LLaMA Model"
    participant LoRA as "LoRA Adapter Weights"
    participant Script as "export_state_dict_checkpoint.py"
    participant State as "State Dict Checkpoint"
    
    Script->>Base: Load base model
    Script->>LoRA: Load LoRA weights
    Script->>Script: Set merge_weights=True
    Note over Script: For q_proj and v_proj layers
    Script->>Script: Translate key names
    Note over Script: HF format → PyTorch format
    Script->>Script: Transform weights
    Note over Script: permute/unpermute operations
    Script->>State: Save state dict and params
    Note over State: ./ckpt directory
```

### Key Transformations

The script performs several transformations:

1. Sets `merge_weights=True` for attention layers
2. Translates Hugging Face key names to the format expected by llama.cpp
3. Applies specific permutations to query and key projection weights
4. Saves model parameters in a JSON file alongside the weights

The weight format translation happens through the `translate_state_dict_key` function that maps Hugging Face model structure to llama.cpp structure:

```python
def translate_state_dict_key(k):
    # Map from HF format to llama.cpp format
    # Example: model.layers.0.self_attn.q_proj.weight
    # becomes: layers.0.attention.wq.weight
```

Sources: [export_state_dict_checkpoint.py:73-108]()

### Using the Export Script

To use the script:

1. Set the environment variable for the base model:
   ```bash
   export BASE_MODEL=decapoda-research/llama-7b-hf
   ```

2. Run the export script:
   ```bash
   python export_state_dict_checkpoint.py
   ```

The script creates:
- A `./ckpt/consolidated.00.pth` file containing the model weights
- A `./ckpt/params.json` file containing the model parameters

Sources: [export_state_dict_checkpoint.py:120-125](), [README.md:97-100]()

## Docker Deployment

Alpaca-LoRA provides Docker support for easy deployment of the inference server. This is useful for:

- Consistent deployment across environments
- Isolating dependencies
- Scaling in production environments

### Docker Setup Options

There are two methods for Docker deployment:

1. **Basic Docker**: Using `docker build` and `docker run`
2. **Docker Compose**: Using `docker-compose` for easier configuration

```mermaid
flowchart TD
    A["Exported or LoRA Model"] --> B{"Deployment Method"}
    
    B -->|"Basic Docker"| C["docker build -t alpaca-lora ."]
    B -->|"Docker Compose"| D["docker-compose up -d --build"]
    
    C --> E["docker run --gpus=all ..."]
    D --> F["Container starts with
    config from docker-compose.yml"]
    
    E --> G["Gradio Interface
    on port 7860"]
    F --> G
    
    G --> H["Web Browser Access"]
```

### Basic Docker Deployment

```bash
# Build the image
docker build -t alpaca-lora .

# Run the container
docker run --gpus=all --shm-size 64g -p 7860:7860 -v ${HOME}/.cache:/root/.cache --rm alpaca-lora generate.py --load_8bit --base_model 'decapoda-research/llama-7b-hf' --lora_weights 'tloen/alpaca-lora-7b'
```

### Docker Compose Deployment

The repository includes a `docker-compose.yml` file that can be used for simpler deployment:

```bash
# Build and start the container
docker-compose up -d --build

# View logs
docker-compose logs -f

# Stop and clean up
docker-compose down --volumes --rmi all
```

Sources: [README.md:102-143]()

## Integration with External Systems

The exported models can be integrated with various external systems for inference.

### Compatible Inference Systems

```mermaid
flowchart LR
    subgraph "Export Formats"
        A["Hugging Face Format"]
        B["PyTorch State Dict"]
    end
    
    subgraph "Integration Options"
        C["Hugging Face Inference API"]
        D["llama.cpp"]
        E["alpaca.cpp"]
        F["Custom Python Applications"]
        G["Alpaca-LoRA-Serve"]
    end
    
    A --> C
    A --> F
    A --> G
    B --> D
    B --> E
    B --> F
```

### Common Integration Paths

1. **llama.cpp**: A C++ implementation for efficient CPU inference
   - Requires the PyTorch state dict format
   - Provides optimized inference on CPU

2. **alpaca.cpp**: A simplified version focused on Alpaca models
   - Uses the same format as llama.cpp
   - Optimized specifically for Alpaca-derived models

3. **Alpaca-LoRA-Serve**: A ChatGPT-style interface
   - Uses Hugging Face format models
   - Provides a familiar chat interface

4. **Hugging Face Hub**: For sharing and collaboration
   - Requires the Hugging Face format
   - Enables easy access and integration with HF ecosystem

Sources: [README.md:154-156]()

## Tuning Deployment Performance

When deploying models, consider these performance optimization options:

### Quantization Options

- **8-bit Quantization**: Use `--load_8bit` flag for memory efficiency
- **4-bit Quantization**: More advanced techniques available in GPTQ or bitsandbytes

### Hardware Considerations

- **GPU Memory**: Match your model size to available GPU memory
- **Multi-GPU**: Use device_map for multi-GPU inference
- **CPU Deployment**: Use the PyTorch state dict export for llama.cpp integration

### Serving Parameters

| Parameter | Description | Impact |
|-----------|-------------|--------|
| `--load_8bit` | Load model in 8-bit precision | Reduces memory usage by ~50% with slight quality loss |
| `--base_model` | Path to base model | Determines the foundation model capabilities |
| `--lora_weights` | Path to LoRA weights | Determines the fine-tuning adaptations |
| `--max_tokens` | Maximum generation length | Affects response time and memory usage |
| `--stream_output` | Stream tokens as generated | Improves perceived latency |

Sources: [README.md:72-76](), [README.md:102-117]()

## Deployment Roadmap

As your deployment needs evolve, consider the following progression:

1. **Local Testing**: Use `generate.py` directly for initial validation
2. **Gradio Interface**: Use the built-in Gradio interface for internal users
3. **Docker Deployment**: Containerize for consistent deployment
4. **Optimized Inference**: Export to specialized formats for production efficiency
5. **Scaling**: Add load balancing and multiple instances as demand grows

Sources: [README.md:65-76](), [README.md:102-143]()

## Common Issues and Solutions

| Issue | Possible Solution |
|-------|------------------|
| Out of memory during export | Use `--device_map=auto` or export in smaller chunks |
| Slow inference | Consider quantization or using llama.cpp |
| Model size too large | Export to 8-bit or 4-bit quantized formats |
| Docker GPU access issues | Ensure nvidia-docker is installed |
| Inference quality degradation | Check quantization settings or try different export formats |

Sources: [README.md:144-149]()

This documentation provides an overview of the export and deployment options for Alpaca-LoRA models. For more specific deployment scenarios, refer to the documentation of the target systems (llama.cpp, Hugging Face, etc.).

---

