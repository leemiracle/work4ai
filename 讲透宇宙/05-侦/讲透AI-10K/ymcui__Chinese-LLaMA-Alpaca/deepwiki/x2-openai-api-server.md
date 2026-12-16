<!-- source: DeepWiki mcp.deepwiki.com · repo ymcui/Chinese-LLaMA-Alpaca · extra page OpenAI API Server · fetched 2026-11-19 -->

# OpenAI API Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [SHA256.md](SHA256.md)
- [pics/screencast.gif](pics/screencast.gif)
- [scripts/langchain/langchain_sum.py](scripts/langchain/langchain_sum.py)
- [scripts/merge_tokenizer/merge_tokenizers.py](scripts/merge_tokenizer/merge_tokenizers.py)
- [scripts/openai_server_demo/README.md](scripts/openai_server_demo/README.md)
- [scripts/openai_server_demo/openai_api_protocol.py](scripts/openai_server_demo/openai_api_protocol.py)
- [scripts/openai_server_demo/openai_api_server.py](scripts/openai_server_demo/openai_api_server.py)

</details>



The OpenAI API Server provides a simple way to deploy Chinese-LLaMA and Chinese-Alpaca models with an interface that mimics the OpenAI API format. This allows developers to use familiar API patterns while leveraging the Chinese language capabilities of these models. The server supports text completions, chat completions, and text embeddings, making it easy to build applications on top of Chinese-LLaMA-Alpaca models.

For information about running inference with other methods like Transformers or Gradio Web Interface, see [Inference Methods](#2.3) and their respective subsections.

## Overview

The OpenAI API Server is a FastAPI-based server that loads Chinese-LLaMA or Chinese-Alpaca models and exposes them through endpoints compatible with the OpenAI API format. This enables seamless integration with existing applications designed for OpenAI's API, with minimal adjustments needed to work with Chinese-LLaMA-Alpaca models.

```mermaid
flowchart TD
    Client["Client Application"] --> API["OpenAI API Server"]
    API --> Model["Chinese-LLaMA/Alpaca Model"]
    
    subgraph "API Endpoints"
        Completions["/v1/completions"]
        ChatCompletions["/v1/chat/completions"]
        Embeddings["/v1/embeddings"]
    end
    
    API --> Completions
    API --> ChatCompletions
    API --> Embeddings
```

Sources: [scripts/openai_server_demo/openai_api_server.py:172-222](), [scripts/openai_server_demo/README.md:1-9]()

## Installation and Setup

Before running the API server, you need to install the required dependencies:

```bash
pip install fastapi uvicorn shortuuid
```

Sources: [scripts/openai_server_demo/README.md:9-12]()

## Server Configuration

The server is configured through command-line arguments. Here are the key parameters:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `--base_model` | Path to the HF format model weights and configuration | Required |
| `--lora_model` | Path to Chinese-Alpaca LoRA weights directory | Optional |
| `--tokenizer_path` | Path to the tokenizer directory | Same as `lora_model` or `base_model` |
| `--gpus` | GPU device IDs to use | "0" |
| `--only_cpu` | Use only CPU for inference | False |
| `--load_in_8bit` | Load model in 8-bit precision | False |
| `--alpha` | Scaling factor for NTK method | "1.0" |

The server loads models differently based on the provided parameters:
- If only `base_model` is provided, it loads a merged/standalone model
- If both `base_model` and `lora_model` are provided, it loads the base model and applies the LoRA weights

Sources: [scripts/openai_server_demo/openai_api_server.py:6-19](), [scripts/openai_server_demo/README.md:19-32]()

## Model Loading Architecture

The server loads the model into memory at startup, supporting both complete models and models with LoRA adapters. Here's how the model loading works:

```mermaid
flowchart TD
    Start["Server Start"] --> LoadTokenizer["Load Tokenizer"]
    LoadTokenizer --> LoadBaseModel["Load Base Model"]
    LoadBaseModel --> CheckVocabSize{"Vocab Size\nMatch?"}
    CheckVocabSize -->|No| ResizeEmbeddings["Resize Model Embeddings"]
    CheckVocabSize -->|Yes| CheckLoRA{"LoRA Model\nProvided?"}
    ResizeEmbeddings --> CheckLoRA
    CheckLoRA -->|Yes| LoadLoRA["Load LoRA Weights"] 
    CheckLoRA -->|No| UseBaseModel["Use Base Model"]
    LoadLoRA --> MoveToDevice["Move to Device"]
    UseBaseModel --> MoveToDevice
    MoveToDevice --> ServerReady["Server Ready"]
```

Sources: [scripts/openai_server_demo/openai_api_server.py:46-77]()

## API Endpoints

The server provides three main endpoints that mimic the OpenAI API:

### 1. Text Completions (`/v1/completions`)

This endpoint generates text completions based on a given prompt. It wraps the prompt in an instruction template suitable for Alpaca models.

#### Request Format:
```json
{
  "prompt": "Tell me about Beijing",
  "max_tokens": 128,
  "temperature": 0.7,
  "top_p": 0.75,
  "top_k": 40,
  "num_beams": 4,
  "repetition_penalty": 1.0,
  "do_sample": true
}
```

#### Response Format:
```json
{
  "id": "cmpl-3watqWsbmYgbWXupsSik7s",
  "object": "text_completion",
  "created": 1686067311,
  "model": "chinese-llama-alpaca",
  "choices": [
    {
      "index": 0,
      "text": "Beijing is the capital of China."
    }
  ]
}
```

Sources: [scripts/openai_server_demo/openai_api_server.py:196-210](), [scripts/openai_server_demo/README.md:35-107]()

### 2. Chat Completions (`/v1/chat/completions`)

This endpoint provides a chat interface with support for multiple conversation turns. It's particularly suitable for Chinese-Alpaca models that are instruction-tuned.

#### Request Format:
```json
{
  "messages": [
    {"role": "user", "message": "Tell me about Hangzhou"},
    {"role": "assistant", "message": "Hangzhou is a beautiful city. What would you like to know?"},
    {"role": "user", "message": "Tell me about West Lake"}
  ],
  "max_tokens": 128,
  "temperature": 0.7
}
```

#### Response Format:
```json
{
  "id": "chatcmpl-5L99pYoW2ov5ra44Ghwupt",
  "object": "chat.completion",
  "created": 1686143170,
  "model": "chinese-llama-alpaca",
  "choices": [
    {"index": 0, "message": {"role": "user", "content": "Tell me about Hangzhou"}},
    {"index": 1, "message": {"role": "assistant", "content": "Hangzhou is a beautiful city. What would you like to know?"}},
    {"index": 2, "message": {"role": "user", "content": "Tell me about West Lake"}},
    {"index": 3, "message": {"role": "assistant", "content": "West Lake is a famous scenic spot in Hangzhou, known as 'paradise on earth'."}}
  ]
}
```

Sources: [scripts/openai_server_demo/openai_api_server.py:174-194](), [scripts/openai_server_demo/README.md:125-227]()

### 3. Text Embeddings (`/v1/embeddings`)

This endpoint generates vector representations (embeddings) for text inputs, which can be used for semantic search, text classification, and other NLP tasks.

#### Request Format:
```json
{
  "input": "今天天气真不错"
}
```

#### Response Format:
```json
{
  "object": "list",
  "data": [
    {
      "object": "embedding",
      "embedding": [0.003643923671916127, -0.0072653163224458694, ...],
      "index": 0
    }
  ],
  "model": "chinese-llama-alpaca"
}
```

Sources: [scripts/openai_server_demo/openai_api_server.py:212-221](), [scripts/openai_server_demo/README.md:247-284]()

## Internal Architecture

The server uses several internal functions to handle different types of requests. Here's how they are connected to the API endpoints:

```mermaid
flowchart TD
    ChatEndpoint["/v1/chat/completions"] --> GenerateChatPrompt["generate_chat_prompt()"]
    CompletionEndpoint["/v1/completions"] --> GenerateCompletionPrompt["generate_completion_prompt()"]
    
    GenerateChatPrompt --> Predict["predict()"]
    GenerateCompletionPrompt --> Predict
    
    EmbeddingEndpoint["/v1/embeddings"] --> GetEmbedding["get_embedding()"]
    
    Predict --> Tokenizer["tokenizer()"]
    Predict --> ModelGenerate["model.generate()"]
    
    GetEmbedding --> ModelForward["model()"]
    
    ModelGenerate --> Decode["tokenizer.decode()"]
    ModelForward --> NormalizeEmbedding["F.normalize()"]
```

Sources: [scripts/openai_server_demo/openai_api_server.py:79-170]()

## Request Processing Flow

The following diagram illustrates the processing flow for a request, from receiving it to returning the response:

```mermaid
sequenceDiagram
    participant Client
    participant APIServer as "OpenAI API Server"
    participant Preprocessor as "Request Preprocessor"
    participant Model as "LLaMA/Alpaca Model"
    participant Postprocessor as "Response Postprocessor"
    
    Client->>APIServer: Send API Request
    APIServer->>Preprocessor: Process Request
    
    alt is Chat Request
        Preprocessor->>Preprocessor: Format with generate_chat_prompt()
    else is Completion Request
        Preprocessor->>Preprocessor: Format with generate_completion_prompt()
    else is Embedding Request
        Preprocessor->>Model: Direct to get_embedding()
    end
    
    Preprocessor->>Model: Send to predict()
    Model->>Model: Generate Text
    Model->>Postprocessor: Raw Output
    Postprocessor->>Postprocessor: Format Response
    Postprocessor->>APIServer: Formatted Response
    APIServer->>Client: Return API Response
```

Sources: [scripts/openai_server_demo/openai_api_server.py:105-170]()

## Advanced Parameters

The API server supports several advanced parameters for controlling the text generation process:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `max_tokens` | Maximum number of tokens to generate | 128 |
| `temperature` | Controls randomness (0.0-2.0) | 0.7 (chat), 0.1 (completion) |
| `top_p` | Nucleus sampling parameter | 0.75 |
| `top_k` | Top-k sampling parameter | 40 |
| `num_beams` | Number of beams for beam search | 4 |
| `repetition_penalty` | Penalty for repeating tokens | 1.0 |
| `do_sample` | Whether to use sampling | True |

These parameters allow fine control over the generation process to suit different application needs:
- Lower `temperature` values (e.g., 0.2) result in more deterministic outputs
- Higher values (e.g., 0.8) produce more diverse and creative responses
- `top_p` and `top_k` control the token selection strategy during random sampling
- `num_beams` controls beam search width (num_beams=1 is greedy decoding)
- `repetition_penalty` helps prevent the model from repeating itself

Sources: [scripts/openai_server_demo/openai_api_server.py:105-144](), [scripts/openai_server_demo/README.md:106-119](), [scripts/openai_server_demo/README.md:229-246]()

## Running the Server

To start the server, use the following command:

```bash
python scripts/openai_server_demo/openai_api_server.py --base_model /path/to/base_model --lora_model /path/to/lora_model --gpus 0,1
```

The server will start on port 19327 and listen on all interfaces (0.0.0.0).

Sources: [scripts/openai_server_demo/openai_api_server.py:224-228](), [scripts/openai_server_demo/README.md:14-17]()

## Best Practices for Model Selection

For optimal performance with the API server, consider the following guidelines:

1. For chat-based applications:
   - Use Chinese-Alpaca models (preferably Pro or Plus variants)
   - These models are instruction-tuned and better suited for dialogue

2. For text completion:
   - Either Chinese-LLaMA or Chinese-Alpaca models can be used
   - Chinese-LLaMA is more suitable for open-ended text generation

3. For embeddings:
   - Any model variant can generate embeddings
   - Embedding dimensions correspond to model size (e.g., 7B models produce 4096-dimensional vectors)

4. Resource considerations:
   - For limited GPU memory, use 8-bit quantization with `--load_in_8bit`
   - For CPU-only deployment, use `--only_cpu`

Sources: [scripts/openai_server_demo/README.md:35-107](), [README.md:90-109]()

## Integration Examples

The OpenAI API Server can be used with various clients that support the OpenAI API format. Here's a simple example using `curl`:

```bash
curl http://localhost:19327/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{   
    "messages": [
      {"role": "user", "message": "Tell me about Chinese history"}
    ],
    "max_tokens": 150,
    "temperature": 0.7
  }'
```

For more complex applications, the server can be integrated with frameworks like LangChain that support the OpenAI API format.

Sources: [scripts/openai_server_demo/README.md:133-142](), [README.md:195-201]()

## Troubleshooting

If you encounter issues with the API server, here are some common problems and solutions:

1. Model loading errors:
   - Verify the SHA256 checksums of model files
   - Ensure model paths are correct and accessible

2. Out of memory errors:
   - Try enabling 8-bit quantization with `--load_in_8bit`
   - Reduce model size (e.g., use 7B instead of 13B)
   - Use fewer GPUs or limit the number of tokens generated

3. Slow generation:
   - Check if the model is running on CPU instead of GPU
   - Reduce beam search parameters or switch to greedy decoding
   - Consider a smaller model variant

Sources: [README.md:246-263](), [SHA256.md:1-7]()

## Limitations

The OpenAI API Server and the underlying Chinese-LLaMA-Alpaca models have some limitations to be aware of:

1. The API mimics OpenAI's API but doesn't implement all features (like streaming responses)
2. Performance depends on the quality of the underlying models
3. Chinese-Alpaca models may produce short responses, especially the Plus versions (Pro versions address this issue)
4. The model might produce content that doesn't align with human values or preferences
5. The server doesn't implement authentication or rate limiting by default

For more robust production deployments, consider adding authentication, rate limiting, and monitoring capabilities.

Sources: [README.md:265-272]()

---

