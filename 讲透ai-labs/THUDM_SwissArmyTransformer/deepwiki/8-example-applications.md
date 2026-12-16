<!-- source: DeepWiki mcp.deepwiki.com · repo THUDM/SwissArmyTransformer · page 8 Example Applications · fetched 2026-11-19 -->

# Example Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/chatglm/README.md](examples/chatglm/README.md)
- [examples/chatglm/chat.py](examples/chatglm/chat.py)
- [examples/chatglm/chat_model.py](examples/chatglm/chat_model.py)
- [examples/chatglm/finetune_chatglm.py](examples/chatglm/finetune_chatglm.py)
- [examples/chatglm/inference_adgen.py](examples/chatglm/inference_adgen.py)
- [examples/chatglm/inference_chatglm.py](examples/chatglm/inference_chatglm.py)
- [examples/chatglm/scripts/finetune_adgen_lora.sh](examples/chatglm/scripts/finetune_adgen_lora.sh)
- [examples/chatglm/scripts/finetune_adgen_ptuning.sh](examples/chatglm/scripts/finetune_adgen_ptuning.sh)
- [examples/chatglm/transform_param.py](examples/chatglm/transform_param.py)
- [examples/cogview/inference_cogview.py](examples/cogview/inference_cogview.py)
- [examples/cogview/inference_cogview_caps.py](examples/cogview/inference_cogview_caps.py)
- [examples/cogview/scripts/text2image_cogview.sh](examples/cogview/scripts/text2image_cogview.sh)
- [examples/glm/inference_glm.py](examples/glm/inference_glm.py)
- [examples/glm/scripts/generate_glm.sh](examples/glm/scripts/generate_glm.sh)

</details>



This page showcases practical applications built using the SwissArmyTransformer (SAT) framework. It demonstrates how to implement and use different types of applications with various models supported by SAT, from text generation and conversations to multimodal applications and fine-tuning methods. For information about model implementations, see [Model Implementations](#5), and for fine-tuning approaches in detail, see [Fine-tuning Approaches](#7).

## Application Types Overview

SAT provides a flexible framework for building various applications with transformer-based models. Below is an overview of the main types of applications that can be created using SAT.

```mermaid
flowchart TD
    subgraph "SAT Example Applications"
        A["Example Applications"] --> B["Conversational Applications"]
        A --> C["Text Generation"]
        A --> D["Multimodal Applications"]
        A --> E["Fine-tuning Applications"]
        
        B --> B1["ChatGLM Chatbot"]
        B --> B2["Batch Inference"]
        
        C --> C1["GLM Text Generation"]
        
        D --> D1["CogView Text-to-Image"]
        D --> D2["Image Captioning"]
        
        E --> E1["P-Tuning"]
        E --> E2["LoRA Fine-tuning"]
    end
```

Sources: [examples/chatglm/README.md](), [examples/glm/inference_glm.py](), [examples/cogview/inference_cogview.py](), [examples/chatglm/finetune_chatglm.py]()

## Conversational Applications

SAT enables building conversational AI systems, primarily through the ChatGLM model family. These applications can process queries and generate coherent, contextually relevant responses, maintaining conversation history for contextual understanding.

### ChatGLM Chatbot

The ChatGLM chatbot application provides a conversational interface using the ChatGLM-6B model. It processes user inputs, maintains conversation history, and generates relevant responses.

```mermaid
sequenceDiagram
    participant "User" as user
    participant "ChatModel" as chatmodel
    participant "SAT BaseModel" as satmodel
    participant "Tokenizer" as tokenizer
    
    user->>chatmodel: query (text)
    chatmodel->>chatmodel: format query with history
    chatmodel->>tokenizer: tokenize query
    tokenizer->>chatmodel: input_ids
    chatmodel->>satmodel: generate(input_ids)
    satmodel->>chatmodel: output_tokens
    chatmodel->>tokenizer: decode(output_tokens)
    tokenizer->>chatmodel: response text
    chatmodel->>chatmodel: process_response
    chatmodel->>user: formatted response
```

Key components of the ChatGLM chatbot:

1. `ChatModel` class: Integrates with the SAT model and provides generation capabilities
2. Conversation formatting: Maintains history and structures multi-turn conversations
3. Response processing: Cleans and formats generated responses

Example usage of the ChatGLM chatbot:

```python
# Initialize the model
model = ChatModel(args)
tokenizer = AutoTokenizer.from_pretrained("THUDM/chatglm-6b", trust_remote_code=True)

# Chat with history tracking
response, history = model.chat(tokenizer, "你好", history=[])
response, history = model.chat(tokenizer, "晚上睡不着应该怎么办", history=history)
```

Sources: [examples/chatglm/chat_model.py:29-189](), [examples/chatglm/chat.py:1-24]()

### Batch Generation

For applications requiring processing of multiple inputs at once, SAT provides batch generation capabilities through the `batch_generate` method in the `ChatModel` class.

```python
# Process multiple queries in a single batch
predictions = model.batch_generate(tokenizer, ["今天天气怎么样？", "你好"])
```

This is useful for:
- Processing multiple user inputs efficiently
- API services that need to handle concurrent requests
- Evaluation scenarios requiring multiple generations

Sources: [examples/chatglm/chat_model.py:191-200]()

## Text Generation Applications

SAT supports general text generation applications through models like GLM, enabling tasks such as creative writing, completion, summarization, and more.

### GLM Text Generation

The GLM text generation application uses GLM models to generate coherent text completions based on prompts. It supports different generation strategies and controls over the generation process.

```mermaid
flowchart TD
    subgraph "GLM Text Generation Pipeline"
        A["Input Text"] --> B["Tokenization"]
        B --> C["Add Mask Token"]
        C --> D["Model Processing"]
        D --> E["filling_sequence"]
        E --> F["Sampling Strategy"]
        F --> G["Generated Output"]
        
        F --> F1["BaseStrategy"]
        F --> F2["BeamSearchStrategy"]
        
        E --> E1["get_masks_and_position_ids_glm"]
    end
```

The GLM text generation system offers:

1. Flexible masking: Supports different masking tokens including `[MASK]`, `[gMASK]`, and `[sMASK]`
2. Multiple sampling strategies: Includes beam search and temperature-based sampling
3. Controllable generation parameters: Allows adjusting temperature, top-k/top-p, and other parameters

Example script for running GLM text generation:

```bash
# Generate text using GLM with beam search
python inference_glm.py \
       --mode inference \
       --fp16 \
       --out-seq-length 200 \
       --input-source ./input.txt \
       --sampling-strategy BeamSearchStrategy
```

Sources: [examples/glm/inference_glm.py:33-146](), [examples/glm/scripts/generate_glm.sh]()

## Multimodal Applications

SAT extends beyond text-only applications to multimodal domains, particularly through the CogView model which enables text-to-image generation.

### CogView Text-to-Image Generation

The CogView application allows generating images from textual descriptions using the CogView model. This enables creative visual content generation based on natural language input.

```mermaid
flowchart TD
    subgraph "CogView Text-to-Image Generation"
        A["Text Description"] --> B["Tokenizer.parse_query"]
        B --> C["Text Tokens + Image Mask Tokens"]
        C --> D["filling_sequence with CachedAutoregressiveModel"]
        D --> E["BaseStrategy with Temperature/TopK"]
        E --> F["Generated Image Tokens"]
        F --> G["Tokenizer.DecodeIds"]
        G --> H["Generated Image"]
    end
```

The text-to-image generation system offers:

1. Text conditional image generation: Generate images based on text descriptions
2. Controllable sampling: Adjust temperature and top-k for different creative outputs
3. Batch processing: Generate multiple images for a single prompt

Example usage:

```bash
# Generate images from text descriptions
python inference_cogview.py \
       --tokenizer-type cogview \
       --mode inference \
       --fp16 \
       --temperature 1.03 \
       --top_k 200 \
       --input-source ./input.txt \
       --output-path samples_text2image
```

Sources: [examples/cogview/inference_cogview.py:25-84](), [examples/cogview/scripts/text2image_cogview.sh]()

### Image Captioning

SAT also supports the reverse direction - generating text descriptions for images. This can be done using the CogView model for image captioning tasks.

Sources: [examples/cogview/inference_cogview_caps.py]()

## Fine-tuning Applications

SAT provides powerful fine-tuning capabilities to adapt pre-trained models for specific tasks while being computationally efficient.

### Advertisement Generation Fine-tuning Example

One practical application showcased in the repository is fine-tuning ChatGLM for advertisement generation (AdGen), demonstrating how to adapt language models for specific commercial applications.

```mermaid
flowchart TD
    subgraph "Parameter-Efficient Fine-tuning Pipeline"
        A["Pre-trained ChatGLM Model"] --> B["Add Fine-tuning Mixin"]
        B --> C["P-Tuning / LoRA"]
        C --> D["Fine-tune on AdvertiseGen Dataset"]
        D --> E["Inference with Fine-tuned Model"]
        E --> F["Generated Advertisements"]
        
        C --> C1["P-Tuning (Prefix Tokens)"]
        C --> C2["LoRA (Low-Rank Adaptation)"]
    end
```

The SAT framework supports two primary parameter-efficient fine-tuning methods:

1. **P-Tuning**: Adds trainable prefix tokens while keeping the base model frozen
   - Implemented via `PTuningV2Mixin` class
   - Requires fewer parameters than full fine-tuning
   - Example configuration in [examples/chatglm/scripts/finetune_adgen_ptuning.sh]()

2. **LoRA Fine-tuning**: Low-rank adaptation of model weights
   - Implemented via `LoraMixin` class
   - Modifies only a small subset of model parameters
   - Example configuration in [examples/chatglm/scripts/finetune_adgen_lora.sh]()

Key components of the fine-tuning application:

```python
# Fine-tuning model definition
class FineTuneModel(ChatGLMModel):
    def __init__(self, args, transformer=None, **kw_args):
        super().__init__(args, transformer=transformer, **kw_args)
        if args.use_ptuning:
            self.add_mixin("ptuning", PTuningV2Mixin(args.num_layers, args.hidden_size // args.num_attention_heads, args.num_attention_heads, args.pre_seq_len))
        if args.use_lora:
            self.add_mixin("lora", LoraMixin(args.num_layers, args.lora_rank), reinit=True)
```

For inference with the fine-tuned model:

```python
# Load fine-tuned model
model, args = ChatModel.from_pretrained(model_path, args, FineTuneModel, prefix='model.')

# Generate advertisements from prompts
tokens = tokenizer(summary, return_tensors='pt')['input_ids'].cuda()
outputs = model.generate(input_ids=tokens, **gen_kwargs)
preds = tokenizer.batch_decode(outputs, skip_special_tokens=True)
```

Sources: [examples/chatglm/finetune_chatglm.py:14-29](), [examples/chatglm/inference_adgen.py](), [examples/chatglm/README.md:19-82]()

## Application Integration

SAT applications can be integrated into larger systems or used as standalone utilities. The following diagram illustrates how SAT applications can be integrated into different environments:

```mermaid
flowchart LR
    subgraph "Application Integration"
        A["SAT Model"] --> B["Python Applications"]
        A --> C["Web Services"]
        A --> D["CLI Tools"]
        
        B --> B1["Jupyter Notebooks"]
        B --> B2["Python Scripts"]
        
        C --> C1["API Endpoints"]
        C --> C2["Chat Interfaces"]
        
        D --> D1["Text Generation CLI"]
        D --> D2["Image Generation CLI"]
    end
```

Key integration patterns:

1. **Python Integration**: Import SAT models and utilities directly in Python applications
2. **CLI Applications**: Use script-based interfaces for text and image generation
3. **Web Services**: Wrap SAT models in API endpoints for remote access

Sources: [examples/chatglm/chat.py](), [examples/glm/inference_glm.py](), [examples/cogview/inference_cogview.py]()

## Performance Considerations

When deploying SAT applications, several performance considerations should be addressed:

| Feature | Description | Relevant Files |
|---------|-------------|----------------|
| Memory Efficiency | Use half-precision (FP16) for inference | [examples/glm/inference_glm.py:52-53]() |
| Batch Processing | Process multiple inputs in parallel | [examples/chatglm/chat_model.py:191-200]() |
| Model Parallelism | Distribute large models across multiple GPUs | [examples/chatglm/transform_param.py:54]() |
| Generation Caching | Use `CachedAutoregressiveMixin` for memory-efficient generation | [examples/glm/inference_glm.py:165]() |

Sources: [examples/glm/inference_glm.py](), [examples/chatglm/chat_model.py](), [examples/chatglm/transform_param.py]()

## Summary

The SAT framework provides a rich set of example applications that demonstrate its versatility and power. From conversational AI and text generation to multimodal applications and efficient fine-tuning, SAT supports a wide range of use cases. These examples serve as building blocks for creating custom applications tailored to specific needs, leveraging the framework's flexibility and extensibility.

---

