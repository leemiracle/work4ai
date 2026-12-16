<!-- source: DeepWiki mcp.deepwiki.com · repo meta-llama/llama-cookbook · page 5 Working with Specific Models · fetched 2026-11-19 -->

# Working with Specific Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [getting-started/build_with_llama_4.ipynb](getting-started/build_with_llama_4.ipynb)
- [src/docs/img/a_llama_dressed_as_a_professional_mountain.jpeg](src/docs/img/a_llama_dressed_as_a_professional_mountain.jpeg)
- [src/docs/img/k1.jpg](src/docs/img/k1.jpg)
- [src/docs/img/k1_resized.jpg](src/docs/img/k1_resized.jpg)
- [src/docs/img/k2.jpg](src/docs/img/k2.jpg)
- [src/docs/img/k2_resized.jpg](src/docs/img/k2_resized.jpg)
- [src/docs/img/k3.jpg](src/docs/img/k3.jpg)

</details>



This page provides detailed guidance on working with specific Llama model variants available in the Llama Cookbook. It covers unique model architectures, setup requirements, and best practices for leveraging specific capabilities of different Llama models. For general inference techniques, see [Inference](#3), and for fine-tuning approaches, see [Fine-tuning](#2).

## Model Variants Overview

The Llama model family includes several variants with different architectures, capabilities, and use cases:

```mermaid
graph TD
    A["Llama Model Family"] --> B["Text-Only Models"]
    A --> C["Multimodal Models"]
    
    B --> D["Llama 3"]
    B --> E["Llama 3.1"]
    B --> F["Llama 4 Scout"]
    
    C --> G["Llama 3.2 Vision"]
    
    F --> F1["17B x 16 Experts MoE Architecture"]
    F --> F2["Long Context Support"]
    F --> F3["Multilingual Capabilities"]
    
    G --> G1["Text + Image Understanding"]
    G --> G2["Use of <|image|> Token"]
    G --> G3["Vision-Language Tasks"]
    
    classDef default font-family:Arial;
```

Sources: [README.md:10-14](), [getting-started/build_with_llama_4.ipynb:26-32]()

## Llama 4 Scout

Llama 4 Scout is a state-of-the-art Mixture-of-Experts (MoE) large language model with multimodal and multilingual capabilities.

### Mixture-of-Experts Architecture

Llama 4 Scout uses a Mixture-of-Experts architecture with 17B parameters across 16 experts:

```mermaid
graph TD
    A["Input"] --> B["Embedding Layer"]
    B --> C["MoE Architecture"]
    C --> D["Output"]
    
    subgraph "MoE Architecture"
        E["Router"] --> F["Expert 1"]
        E --> G["Expert 2"]
        E --> H["Expert ..."]
        E --> I["Expert 16"]
        
        F --> J["Gating Mechanism"]
        G --> J
        H --> J
        I --> J
    end
    
    J --> D
    
    classDef default font-family:Arial;
```

The MoE architecture allows for scaling up model size while maintaining efficient inference by activating only a subset of experts for each input token.

Sources: [getting-started/build_with_llama_4.ipynb:62-64]()

### Environment Setup

Requirements for running Llama 4 Scout:

- At least 4 GPUs with ≥ 80GB each for optimal performance
- Latest version of `vllm` for faster inference and long context support
- Latest version of `transformers` to load Llama 4 models

For accelerated downloads, Xet is recommended when downloading from Hugging Face.

Sources: [getting-started/build_with_llama_4.ipynb:51-57]()

### Loading and Inference

#### Using vLLM (Recommended for Performance)

For optimal performance, especially with long context windows, vLLM is recommended. Here's how the model is loaded:

```mermaid
graph LR
    A["Initialize vLLM"] --> B["Load Model"]
    B --> C["Set Tensor Parallel Size"]
    C --> D["Configure Max Model Length"]
    D --> E["Enable Attention Temperature Tuning"]
    E --> F["Run Inference"]
    
    classDef default font-family:Arial;
```

Important configurations:
- Set `tensor_parallel_size` based on available GPUs
- Configure `max_model_len` for context window size
- Enable `attn_temperature_tuning` for best long context performance

Sources: [getting-started/build_with_llama_4.ipynb:110-121]()

### Long Context Support

Llama 4 Scout supports up to 10M tokens in its context window. With 8x H100 GPUs using BF16 precision, you can process up to 1.4M tokens.

Key considerations for long context:
- Enable `attn_temperature_tuning` for optimal performance
- Use vLLM for faster processing of large context windows
- Effective processing time: approximately 3 minutes for 900k tokens

Sources: [getting-started/build_with_llama_4.ipynb:74-78]()

### Key Features

#### Multilingual Capabilities

Llama 4 Scout has enhanced support for multiple languages, enabling:
- Cross-lingual question answering
- Translation tasks
- Non-English text generation and understanding

#### Multimodal Understanding

The model can process both text and images:
- Single image understanding
- Multi-image reasoning
- Visual question answering

#### Function Calling with Image Understanding

Llama 4 Scout can:
- Analyze images and extract structured data
- Call external functions based on image content
- Integrate vision understanding with procedural execution

Sources: [getting-started/build_with_llama_4.ipynb:36-39](), [README.md:10-14]()

## Llama 3.2 Vision

Llama 3.2 Vision is a multimodal model capable of understanding both text and images.

### Multimodal Architecture

```mermaid
graph TD
    A["Input"] --> B["Text Input"]
    A --> C["Image Input"]
    
    B --> D["Text Embedding"]
    C --> E["Vision Encoder"]
    
    D --> F["Multimodal Fusion"]
    E --> F
    
    F --> G["Llama 3.2 Core"]
    G --> H["Text Output"]
    
    classDef default font-family:Arial;
```

Sources: [README.md:37-38]()

### Image Input Format

Llama 3.2 Vision uses a special token `<|image|>` to represent input images in the prompt. The model follows the same prompt template as Llama 3.1, with this additional token for multimodal inputs.

```
System: <system_prompt>
User: <text_query> <|image|> <additional_text>
Assistant: <response>
```

Sources: [README.md:37-38]()

### Use Cases

1. **Image Understanding**: Analyzing and describing image content
2. **Visual Question Answering**: Responding to questions about image content
3. **Multi-Image Reasoning**: Comparing or analyzing multiple images
4. **Image-Guided Tool Use**: Calling functions based on image content

Sources: [README.md:12-13]()

## Model Selection Guidelines

The following decision tree can help determine which Llama model is most appropriate for your use case:

```mermaid
graph TD
    A["Start: Define Task"] --> B{"Requires Image Understanding?"}
    B -- "Yes" --> C["Use Llama 3.2 Vision"]
    B -- "No" --> D{"Need Long Context?"}
    
    D -- "Yes" --> E["Use Llama 4 Scout"]
    D -- "No" --> F{"Need Multilingual Support?"}
    
    F -- "Yes" --> E
    F -- "No" --> G{"Need High Reasoning?"}
    
    G -- "Yes" --> E
    G -- "No" --> H["Use Llama 3 or 3.1"]
    
    classDef default font-family:Arial;
```

### Comparison Table

| Feature | Llama 3 | Llama 3.1 | Llama 4 Scout | Llama 3.2 Vision |
|---------|---------|-----------|---------------|------------------|
| Architecture | Dense | Dense | MoE (17B x 16E) | Multimodal |
| Image Support | No | No | Yes | Yes |
| Context Length | Medium | Medium | Up to 10M tokens | Medium |
| Multilingual | Basic | Enhanced | Advanced | Enhanced |
| Function Calling | Yes | Yes | Yes | Yes |
| Best For | General text tasks | Enhanced reasoning | Long-form, complex tasks | Visual understanding |

Sources: [README.md:10-14](), [getting-started/build_with_llama_4.ipynb:62-64]()

## Best Practices

### For Llama 4 Scout

1. **Efficient Hardware Utilization**:
   - Use multiple GPUs in parallel
   - Leverage tensor parallelism for optimal performance

2. **Long Context Optimization**:
   - Always enable attention temperature tuning
   - Use streaming mode for large outputs

3. **Prompt Engineering**:
   - Be explicit and detailed in instructions
   - Break complex tasks into smaller components

Sources: [getting-started/build_with_llama_4.ipynb:110-121]()

### For Llama 3.2 Vision

1. **Image Handling**:
   - Ensure image is clearly visible and relevant to the query
   - Position the `<|image|>` token at appropriate location in the prompt

2. **Multi-Image Processing**:
   - Use multiple `<|image|>` tokens for multiple images
   - Add descriptive text between images for better context

3. **Mixed Modality Tasks**:
   - Clearly separate visual questions from text-only questions
   - Provide clear instructions for how the model should combine information

Sources: [README.md:37-38]()

## Common Issues and Troubleshooting

### Memory Management

- For Llama 4 Scout, if you encounter OOM errors, try reducing the `max_model_len` parameter
- Consider using half-precision (bf16) for larger models
- Use tensor parallelism across multiple GPUs for large models

### Inference Optimization

- For faster inference, use vLLM instead of Transformers directly
- Enable hardware-specific optimizations like CUDA graphs where available
- Consider quantization for deployment to resource-constrained environments

Sources: [getting-started/build_with_llama_4.ipynb:110-121]()

---

