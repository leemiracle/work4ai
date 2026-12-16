<!-- source: DeepWiki mcp.deepwiki.com · repo h2oai/h2ogpt · page 3 LLM Integration · fetched 2026-11-19 -->

# LLM Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/FAQ.md](docs/FAQ.md)
- [docs/README_CPU.md](docs/README_CPU.md)
- [docs/README_DOCKER.md](docs/README_DOCKER.md)
- [docs/README_GPU.md](docs/README_GPU.md)
- [docs/README_InferenceServers.md](docs/README_InferenceServers.md)
- [docs/setup_docker_linux.sh](docs/setup_docker_linux.sh)
- [src/export_hf_checkpoint.py](src/export_hf_checkpoint.py)
- [src/gen.py](src/gen.py)
- [src/gpt4all_llm.py](src/gpt4all_llm.py)
- [src/gpt_langchain.py](src/gpt_langchain.py)
- [src/gradio_runner.py](src/gradio_runner.py)
- [src/h2oai_pipeline.py](src/h2oai_pipeline.py)
- [src/stopping.py](src/stopping.py)
- [src/utils.py](src/utils.py)
- [src/version.py](src/version.py)
- [tests/test4gpus.sh](tests/test4gpus.sh)
- [tests/test_cli.py](tests/test_cli.py)
- [tests/test_client_calls.py](tests/test_client_calls.py)
- [tests/test_inference_servers.py](tests/test_inference_servers.py)
- [tests/test_long_context.py](tests/test_long_context.py)
- [tests/test_utils.py](tests/test_utils.py)
- [tests/utils.py](tests/utils.py)

</details>



This page documents how h2oGPT integrates with diverse language models, covering the mechanisms for loading, configuring, and utilizing local models, remote inference servers, and external API-based LLMs. For information about document processing and langchain integration, see [Document Q&A System](#4).

## Overview of LLM Integration Architecture

h2oGPT's flexible architecture enables it to work with a wide variety of LLM backends, from locally loaded models to remote inference servers and commercial APIs. This design allows users to choose the most appropriate model deployment based on their hardware capabilities, performance requirements, and privacy needs.

```mermaid
flowchart TD
    subgraph "Client Interface"
        CLI["Command Line"]
        Gradio["Gradio Web UI"]
        API["OpenAI-Compatible API"]
    end

    subgraph "Core Engine"
        GenModule["gen.py (Generation Engine)"]
        ModelUtils["model_utils.py"]
    end

    subgraph "Model Access Layer"
        LocalLLMs["Local Models"]
        InferenceServers["Inference Servers"]
        ExternalAPIs["External APIs"]
    end

    subgraph "Local Models"
        HFModels["HuggingFace Transformers"]
        LlamaCpp["llama.cpp Models (GGUF)"]
        GPT4All["GPT4All Models"]
    end

    subgraph "Inference Servers"
        TGI["Text Generation Inference"]
        vLLM["vLLM Server"]
        OtherGradio["Other Gradio Servers"]
        ollama["Ollama Server"]
    end

    subgraph "External APIs"
        OpenAI["OpenAI API"]
        Azure["Azure OpenAI"]
        Anthropic["Anthropic Claude"]
        Google["Google Gemini"]
        Mistral["Mistral AI"]
        Others["Other API Services"]
    end

    Client Interface --> GenModule
    GenModule --> ModelUtils
    ModelUtils --> LocalLLMs
    ModelUtils --> InferenceServers 
    ModelUtils --> ExternalAPIs
```

Sources: [src/gen.py:113-663](), [src/model_utils.py](), [src/utils.py:606-642]()

## Model Types and Configuration

h2oGPT supports multiple model types, each with different capabilities, resource requirements, and integration methods.

### Local Models

Local models run directly on your hardware with various optimization options:

| Model Type | Description | Loading Options | Example |
|------------|-------------|-----------------|---------|
| HuggingFace | Models from HuggingFace Hub or local directory | 4-bit/8-bit quantization, FlashAttention | `--base_model=HuggingFaceH4/zephyr-7b-beta` |
| llama.cpp | GGUF format models | GPU layers, mlock, batch size | `--base_model=llama --model_path_llama=<path_to_gguf>` |
| GPT4All | Pre-packaged models with their runtime | Thread count control | `--base_model=gpt4all_llama` |
| AutoGPTQ | Quantized models using GPTQ format | Uses AutoGPTQ library | `--base_model=TheBloke/Llama-2-7b-Chat-GPTQ --load_gptq=model` |

The loading process applies various optimizations depending on your hardware and settings:

```mermaid
flowchart TD
    User["User Input"] --> ConfigCheck{"Check Model Config"}
    ConfigCheck -->|"HuggingFace Model"| HFRoute["Load with transformers"]
    ConfigCheck -->|"llama.cpp (GGUF)"| LLamaRoute["Load with llama.cpp"]
    ConfigCheck -->|"GPT4All"| GPT4AllRoute["Load with GPT4All"]
    
    HFRoute --> QuantCheck{"Quantization Selected?"}
    QuantCheck -->|"Yes (4-bit)"| Load4Bit["Load in 4-bit with bitsandbytes"]
    QuantCheck -->|"Yes (8-bit)"| Load8Bit["Load in 8-bit with bitsandbytes"]
    QuantCheck -->|"No"| LoadFull["Load full precision"]
    
    LLamaRoute --> LLamaConfig["Configure llama.cpp parameters"]
    LLamaConfig --> LoadLLama["Load GGUF model"]
    
    GPT4AllRoute --> GPT4AllConfig["Configure GPT4All parameters"]
    GPT4AllConfig --> LoadGPT4All["Load GPT4All model"]
    
    LoadFull --> ModelReady["Return Model, Tokenizer, and Device"]
    Load4Bit --> ModelReady
    Load8Bit --> ModelReady
    LoadLLama --> ModelReady
    LoadGPT4All --> ModelReady
```

Sources: [src/gen.py:113-663](), [src/gpt4all_llm.py:16-47](), [src/utils.py:152-164]()

### Inference Servers

h2oGPT can connect to several types of remote inference servers:

| Server Type | Description | Connection Format |
|-------------|-------------|------------------|
| Text Generation Inference | HuggingFace's serving solution | `--inference_server="http://server:port"` |
| vLLM | High-throughput serving solution | `--inference_server="vllm:http://server:port/v1"` |
| vLLM Chat | Chat interface for vLLM | `--inference_server="vllm_chat:http://server:port/v1"` |
| Ollama | Local model serving solution | `--inference_server="vllm_chat:http://localhost:11434/v1"` |
| Other Gradio | Another h2oGPT instance | `--inference_server="http://server:port"` |

### External API Services

h2oGPT integrates with commercial API services:

| API Service | Description | Connection Format |
|-------------|-------------|------------------|
| OpenAI | GPT models from OpenAI | `--inference_server="openai_chat" --base_model="gpt-3.5-turbo"` |
| OpenAI Azure | Azure-hosted OpenAI models | `--inference_server="openai_azure_chat:<deployment_name>:<url>:<api_version>:<key>"` |
| Anthropic | Claude models | `--inference_server="anthropic" --base_model="claude-2.1"` |
| Google | Gemini models | `--inference_server="google" --base_model="gemini-pro"` |
| MistralAI | Mistral models | `--inference_server="mistralai" --base_model="mistral-medium"` |
| AWS SageMaker | AWS-hosted models | `--inference_server="sagemaker_chat:<endpoint_name>"` |
| Replicate | Hosted models on Replicate | `--inference_server="replicate:<model_string>"` |
| Groq | High-speed inference | `--inference_server="groq:<api_key>"` |

Sources: [src/gen.py:578-663](), [src/utils.py:499-608]()

## Model Loading Process

The model loading process in h2oGPT is handled by the `get_model` function with various helper functions for specific model types.

```mermaid
sequenceDiagram
    participant User
    participant GenModule as "gen.py"
    participant ModelUtils as "model_utils.py"
    participant Loaders as "Specific Loaders"
    participant ModelBackend as "Model Backend"
    
    User->>GenModule: Launch with model parameters
    GenModule->>ModelUtils: get_model(base_model, ...)
    
    alt Local HuggingFace Model
        ModelUtils->>Loaders: get_hf_model(...)
        Loaders->>ModelBackend: AutoModelForCausalLM.from_pretrained(...)
    else Local llama.cpp Model
        ModelUtils->>Loaders: get_model_tokenizer_llama(...)
        Loaders->>ModelBackend: Llama(model_path, ...)
    else GPT4All Model
        ModelUtils->>Loaders: get_model_tokenizer_gpt4all(...)
        Loaders->>ModelBackend: GPT4All(model_name, ...)
    else Inference Server
        ModelUtils->>Loaders: get_client_from_inference_server(...)
        Loaders->>ModelBackend: Set up client for remote server
    end
    
    ModelBackend-->>Loaders: Return model instance
    Loaders-->>ModelUtils: Return model, tokenizer
    ModelUtils-->>GenModule: Return model, tokenizer, device
```

The loading process includes these key steps:

1. Parse and validate model configuration parameters
2. Determine the model type (HuggingFace, llama.cpp, GPT4All, external)
3. Apply appropriate loading optimizations (quantization, etc.)
4. Initialize the model and tokenizer
5. Set up generation parameters

Sources: [src/gen.py:113-663](), [src/model_utils.py](), [src/gpt4all_llm.py:16-47]()

## Inference and Generation

Once a model is loaded, h2oGPT handles text generation through a consistent interface regardless of the underlying model type. 

```mermaid
flowchart TD
    GenStartPoint["evaluate() function"]
    GenStartPoint --> PrepInput["Prepare inputs (instruction, context)"]
    PrepInput --> PromptFormat["Format prompt with Prompter"]
    PromptFormat --> GetModel["Get current model state"]
    
    GetModel --> ModelCheck{"Model Type?"}
    ModelCheck -->|"Local Model"| LocalGen["Generate with model.generate()"]
    ModelCheck -->|"Inference Server"| ServerGen["Send request to inference server"]
    ModelCheck -->|"External API"| APIGen["Make API call"]
    
    LocalGen --> ProcessOutput["Process generation output"]
    ServerGen --> ProcessOutput
    APIGen --> ProcessOutput
    
    ProcessOutput --> ApplyStop["Apply stopping criteria"]
    ApplyStop --> RemoveRefs["Remove references/citations"]
    RemoveRefs --> ReturnResponse["Return generated response"]
```

### Key Generation Parameters

h2oGPT supports a wide range of generation parameters that can be customized:

| Parameter | Description | Default |
|-----------|-------------|---------|
| temperature | Controls randomness (higher = more random) | 0.1-0.7 |
| top_p | Nucleus sampling parameter | 0.7 |
| top_k | Limits vocabulary to top K tokens | 40 |
| num_beams | Number of beams for beam search | 1 |
| max_new_tokens | Maximum number of tokens to generate | 512 |
| min_new_tokens | Minimum number of tokens to generate | None |
| repetition_penalty | Penalizes repeated tokens | 1.0-1.2 |
| early_stopping | Whether to stop early in beam search | False |
| max_time | Maximum generation time in seconds | None |

Sources: [src/gen.py:113-663](), [src/h2oai_pipeline.py:1-71]()

## Prompt Handling

h2oGPT uses a sophisticated prompt handling system to ensure that models receive properly formatted inputs based on their expected prompt structure.

```mermaid
flowchart TD
    GetPrompt["get_prompt() function"] --> PromptTypeCheck{"Prompt Type?"}
    
    PromptTypeCheck -->|"human_bot"| HumanBot["Format as human/bot dialogue"]
    PromptTypeCheck -->|"llama2"| Llama2["Format as Llama2 system/user/assistant"]
    PromptTypeCheck -->|"mistral"| Mistral["Format as Mistral's expected prompt"]
    PromptTypeCheck -->|"vicuna"| Vicuna["Format as Vicuna prompt"]
    PromptTypeCheck -->|"unknown"| ChatTemplate["Use model's chat template"]
    
    HumanBot --> FormatPrompt["Return formatted prompt"]
    Llama2 --> FormatPrompt
    Mistral --> FormatPrompt
    Vicuna --> FormatPrompt
    ChatTemplate --> FormatPrompt
```

The prompt handling system:

1. Identifies the appropriate prompt template based on the model type
2. Formats user input, system prompts, and chat history according to the template
3. Handles special cases for models with built-in chat templates
4. Manages context length constraints

Example prompt formats:

| Prompt Type | Format Structure |
|-------------|------------------|
| human_bot | "Human: {instruction}\n\nBot: " |
| llama2 | "<s>[INST] <<SYS>>\n{system_prompt}\n<</SYS>>\n\n{instruction} [/INST]" |
| vicuna | "USER: {instruction}\nASSISTANT: " |
| chatgpt | Chain of messages with roles (system, user, assistant) |

Sources: [src/prompter.py](), [src/prompter_utils.py](), [src/h2oai_pipeline.py:1-71]()

## External Service Integration

h2oGPT's integration with external services involves several components:

```mermaid
flowchart TD
    subgraph "Client Interface"
        CLI["Command Line Interface"]
        WebUI["Gradio Web UI"]
        API["OpenAI-Compatible API"]
    end

    subgraph "External Service Connectors"
        OpenAIClient["OpenAI Client"]
        AnthropicClient["Anthropic Client"]
        GoogleClient["Google Generative AI Client"]
        MistralClient["MistralAI Client"]
        GroqClient["Groq Client"]
        InferenceServerClient["Inference Server Client"]
    end

    subgraph "External Model Services"
        OpenAIAPI["OpenAI API"]
        AzureOpenAI["Azure OpenAI"]
        Claude["Anthropic Claude"]
        Gemini["Google Gemini"]
        MistralModels["Mistral AI Models"]
        GroqAPI["Groq API"]
        TGIServer["Text Generation Inference"]
        vLLMServer["vLLM Server"]
    end

    CLI --> GenModule["gen.py"]
    WebUI --> GenModule
    API --> GenModule
    
    GenModule --> ModelUtils["model_utils.py"]
    ModelUtils --> get_client["get_client_from_inference_server()"]
    
    get_client --> OpenAIClient
    get_client --> AnthropicClient
    get_client --> GoogleClient
    get_client --> MistralClient
    get_client --> GroqClient
    get_client --> InferenceServerClient
    
    OpenAIClient --> OpenAIAPI
    OpenAIClient --> AzureOpenAI
    AnthropicClient --> Claude
    GoogleClient --> Gemini
    MistralClient --> MistralModels
    GroqClient --> GroqAPI
    InferenceServerClient --> TGIServer
    InferenceServerClient --> vLLMServer
```

The integration process involves:

1. Parsing the inference server string to determine the type of external service
2. Setting up the appropriate client with authentication
3. Converting h2oGPT's generation parameters to the service's expected format
4. Handling streaming responses when applicable
5. Processing and returning the results in a consistent format

Sources: [src/gen.py:578-663](), [src/gpt_langchain.py:595-726](), [src/model_utils.py]()

## Performance Optimization

h2oGPT provides several options for optimizing LLM performance:

| Optimization | Description | Applicable Models |
|--------------|-------------|-------------------|
| 8-bit Quantization | Reduces memory by using 8-bit precision | HuggingFace models |
| 4-bit Quantization | Further reduces memory with 4-bit precision | HuggingFace models |
| GPTQ | Pre-quantized models using GPTQ method | HuggingFace models |
| AWQ | Pre-quantized models using AWQ method | HuggingFace models |
| Flash Attention 2 | Faster attention implementation | HuggingFace models |
| GPU Offloading | Offload model layers to GPU | llama.cpp models |
| n_gpu_layers | Control how many layers go to GPU | llama.cpp models |
| n_batch | Batch size for prompt processing | llama.cpp models |
| mlock | Lock model in memory to prevent swapping | llama.cpp models |

These optimizations can be configured through command-line parameters or in the Models tab of the UI.

Sources: [src/gen.py:113-663](), [src/utils.py:152-164]()

## Conclusion

h2oGPT's flexible LLM integration architecture allows it to work with a wide variety of model types and deployments, from local models optimized for your hardware to remote inference servers and commercial APIs. This flexibility makes h2oGPT adaptable to different use cases, performance requirements, and privacy needs.

By supporting numerous model formats, optimization techniques, and inference backends, h2oGPT can serve as a unified interface for interacting with the ever-expanding ecosystem of large language models.

---

