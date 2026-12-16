<!-- source: DeepWiki mcp.deepwiki.com · repo meta-llama/llama-cookbook · page 3 Inference · fetched 2026-11-19 -->

# Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/scripts/spellcheck_conf/wordlist.txt](.github/scripts/spellcheck_conf/wordlist.txt)
- [README.md](README.md)
- [getting-started/finetuning/datasets/ocrvqa_dataset.py](getting-started/finetuning/datasets/ocrvqa_dataset.py)
- [getting-started/inference/local_inference/multi_modal_infer.py](getting-started/inference/local_inference/multi_modal_infer.py)

</details>



This page provides an overview of inference capabilities available within the Llama Cookbook repository. Inference refers to the process of using trained Llama models to generate outputs from inputs. This document covers both text-only and multi-modal inference options, along with available deployment approaches. For fine-tuning Llama models, see [Fine-tuning](#2).

## Inference System Overview

The Llama Cookbook provides support for running inference with various Llama model variants across different deployment scenarios. The inference system is designed to accommodate text-only models (such as Llama 3, Llama 3.1, and Llama 4 Scout) as well as multi-modal models (such as Llama 3.2 Vision).

```mermaid
graph TD
    A["Inference System"] --> B["Text-only Inference"]
    A --> C["Multi-modal Inference"]
    
    B --> D["Model Types"]
    D --> D1["Llama 3"]
    D --> D2["Llama 3.1"]
    D --> D3["Llama 4 Scout"]
    
    C --> E["Model Types"] 
    E --> E1["Llama 3.2 Vision"]
    
    B --> F["Deployment Options"]
    C --> F
    F --> F1["Local Inference"]
    F --> F2["vLLM Integration"]
    F --> F3["TGI Integration"]
    F --> F4["Cloud APIs"]
    
    B --> G["Applications"]
    C --> G
    G --> G1["Chatbots"]
    G --> G2["RAG Systems"]
    G --> G3["Code Generation"]
    G --> G4["Safety/Guardrails"]
```

Sources: [README.md:5-19]()

## Text Inference

Text inference involves processing text-only prompts using Llama models to generate text completions. The Llama Cookbook supports inference with various text models including Llama 3, Llama 3.1, and the new Llama 4 Scout model.

Key capabilities include:
- Single-turn and multi-turn conversations
- Prompt engineering with specific templates
- Structured outputs (JSON, code, etc.)
- System prompts for controlling model behavior

## Multi-modal Inference

Multi-modal inference allows processing of both text and image inputs. The primary multi-modal model supported is Llama 3.2 Vision, which can analyze images and respond to questions or instructions about the image content.

```mermaid
graph LR
    A["Multi-modal Inference Process"] --> B["Input Processing"]
    B --> B1["Image Processing"]
    B --> B2["Text Prompt Processing"]
    
    B1 --> C["Model Input Preparation"]
    B2 --> C
    
    C --> D["MllamaProcessor.apply_chat_template()"]
    D --> E["Model Inference"]
    E --> F["Response Decoding"]
    
    subgraph "In-code Implementation"
        G["process_image()"] --> H["generate_text_from_image()"]
        H --> I["model.generate()"]
        I --> J["processor.decode()"]
    end
```

The multi-modal inference pipeline handles:
1. Image preprocessing (resizing, normalization)
2. Text prompt formatting according to model requirements
3. Combining image and text inputs in the required format
4. Generating text responses based on both inputs

The repository includes a script for multi-modal inference that supports both command-line usage and a Gradio web interface:

```python
# Example from multi_modal_infer.py
def generate_text_from_image(model, processor, image, prompt_text, temperature, top_p):
    conversation = [
        {
            "role": "user",
            "content": [{"type": "image"}, {"type": "text", "text": prompt_text}],
        }
    ]
    prompt = processor.apply_chat_template(conversation, add_generation_prompt=True, tokenize=False)
    inputs = processor(image, prompt, text_kwargs={"add_special_tokens": False}, return_tensors="pt").to(device)
    output = model.generate(**inputs, temperature=temperature, top_p=top_p, max_new_tokens=MAX_OUTPUT_TOKENS)
    return processor.decode(output[0])[len(prompt):]
```

Sources: [getting-started/inference/local_inference/multi_modal_infer.py:64-94]()

### Multi-modal Data Formats

For multi-modal models like Llama 3.2 Vision, inputs are structured in a specific format that combines images and text. The conversation format follows this structure:

```
[
    {
        "role": "user",
        "content": [
            {"type": "image"},
            {"type": "text", "text": "What's in this image?"}
        ]
    }
]
```

The special token `<|image|>` is used to represent the image in the model's input sequence. This token is handled by the processor which embeds the image data appropriately for the model.

Sources: [README.md:37-38](), [getting-started/inference/local_inference/multi_modal_infer.py:77-83]()

## Deployment Options

The Llama Cookbook provides several deployment paths for inference:

```mermaid
graph TD
    A["Deployment Options"] --> B["Local Inference"]
    A --> C["Server-based Inference"]
    A --> D["Cloud APIs"]
    
    B --> B1["Direct Torch Inference"]
    B --> B2["Quantized Models"]
    
    C --> C1["vLLM"]
    C --> C2["Text Generation Inference (TGI)"]
    
    D --> D1["Together AI"]
    D --> D2["Azure AI"]
    D --> D3["Other Providers"]
    
    subgraph "Performance Considerations"
        E["Memory Requirements"]
        F["Throughput"]
        G["Latency"]
        H["Hardware Acceleration"]
    end
```

### Local Inference

Local inference involves running the model directly on local hardware, which is suitable for experimentation and development. The repository provides examples for local inference with both text-only and multi-modal models.

For multi-modal models, the local inference implementation requires:
- A GPU with sufficient VRAM (typically 16GB+ for smaller models)
- Installation of required dependencies
- Hugging Face authentication for model downloads

The local inference implementation uses the Hugging Face Transformers library with Accelerate for device placement optimization:

```python
# Initialize accelerator
accelerator = Accelerator()
device = accelerator.device

# Load model and processor
model = MllamaForConditionalGeneration.from_pretrained(
    model_name,
    torch_dtype=torch.bfloat16,
    use_safetensors=True,
    device_map=device,
    token=hf_token,
)
processor = MllamaProcessor.from_pretrained(
    model_name, token=hf_token, use_safetensors=True
)
```

Sources: [getting-started/inference/local_inference/multi_modal_infer.py:13-52]()

### Server-based Inference

For production deployments, server-based inference options provide better performance and scalability:

1. **vLLM Integration**: Optimized for throughput using PagedAttention for efficient memory usage
2. **Text Generation Inference (TGI)**: Deployment-ready inference server with HTTP/gRPC endpoints

These options provide:
- Higher throughput via batching and optimized kernels
- Lower memory usage through optimized attention mechanisms
- Scalable deployments suitable for production

## Inference with Fine-tuned Models

The Llama Cookbook also supports inference with fine-tuned models, including those using Parameter-Efficient Fine-Tuning (PEFT) methods like LoRA. The multi-modal inference script demonstrates loading a LoRA adapter:

```python
if finetuning_path and os.path.exists(finetuning_path):
    print(f"Loading LoRA adapter from '{finetuning_path}'...")
    model = PeftModel.from_pretrained(
        model, finetuning_path, is_adapter=True, torch_dtype=torch.bfloat16
    )
    print("LoRA adapter merged successfully")
```

This allows specialized models to be deployed using the same inference pipeline, benefiting from task-specific fine-tuning while maintaining the general capabilities of the base model.

Sources: [getting-started/inference/local_inference/multi_modal_infer.py:54-59]()

## Performance Considerations

When implementing inference with Llama models, several performance factors should be considered:

| Factor | Description | Impact |
|--------|-------------|--------|
| Model Size | Number of parameters (7B to 70B+) | Memory usage, inference speed |
| Precision | FP16, BF16, INT8/4 (quantized) | Memory usage vs accuracy tradeoff |
| Batch Size | Number of concurrent requests | Throughput vs latency tradeoff |
| Context Length | Maximum sequence length | Memory usage, processing time |
| Hardware | CPU, GPU, specialized accelerators | Overall performance and scaling |

Quantization and optimized serving solutions like vLLM can significantly improve inference performance, especially for resource-constrained environments.

## See Also

- [Local Inference](#3.1) - Detailed guide for running inference locally
- [Multi-modal Inference](#3.2) - Working with multi-modal models like Llama 3.2 Vision
- [Deployment Options](#3.3) - Various deployment methods including vLLM, TGI, and API integrations
- [Fine-tuning](#2) - Overview of fine-tuning capabilities

---

