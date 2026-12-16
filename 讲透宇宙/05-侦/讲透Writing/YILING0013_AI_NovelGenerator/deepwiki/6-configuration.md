<!-- source: DeepWiki mcp.deepwiki.com · repo YILING0013/AI_NovelGenerator · page 6 Configuration · fetched 2026-11-12 -->

# Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- config_manager.py
- embedding_adapters.py
- llm_adapters.py
- requirements.txt
- tooltips.py
- ui/config_tab.py
- utils.py

</details>



The AI Novel Generator allows extensive configuration of its language model and embedding capabilities to support different AI providers, model types, and performance parameters. This page documents how to configure the system properly to work with various LLM and embedding model providers.

For information about the overall system architecture, see [System Architecture](#2), and for details on novel generation process, see [Novel Generation Process](#4).

## Configuration Overview

The configuration system allows users to:

1. Configure large language model (LLM) settings for text generation
2. Configure embedding model settings for semantic search 
3. Test configurations to ensure connectivity
4. Save and load configurations between sessions

```mermaid
flowchart TD
    subgraph "Configuration Management"
        ConfigUI["Configuration UI"]
        ConfigFile["config.json"]
        ConfigManager["Config Manager"]
    end

    subgraph "Adapter Creation"
        LLMFactory["LLMFactory\ncreate_llm_adapter()"]
        EmbeddingFactory["EmbeddingFactory\ncreate_embedding_adapter()"]
    end

    subgraph "Model Adapters"
        LLMAdapter["BaseLLMAdapter"]
        EmbeddingAdapter["BaseEmbeddingAdapter"]
    end

    ConfigUI -- "Save settings" --> ConfigManager
    ConfigManager -- "Save to disk" --> ConfigFile
    ConfigFile -- "Load from disk" --> ConfigManager
    ConfigManager -- "Load settings" --> ConfigUI
    
    ConfigManager -- "LLM parameters" --> LLMFactory
    ConfigManager -- "Embedding parameters" --> EmbeddingFactory
    
    LLMFactory -- "Creates" --> LLMAdapter
    EmbeddingFactory -- "Creates" --> EmbeddingAdapter
    
    LLMAdapter --> NovelGeneration["Novel Generation Process"]
    EmbeddingAdapter --> NovelGeneration
```

Sources: [llm_adapters.py:341-376](), [embedding_adapters.py:290-313](), [config_manager.py:10-28](), [ui/config_tab.py:35-47]()

## Configuration Interface

The configuration interface is accessed through the main application's Configuration tab. It consists of two sub-tabs:

1. **LLM Model settings**: For configuring the large language model used for text generation
2. **Embedding settings**: For configuring the embedding model used for vector search

Each tab contains fields for API keys, model selection, and performance parameters. The bottom of the configuration panel includes buttons to save configurations to a file and load them into the application.

```mermaid
classDiagram
    class ConfigTab {
        +build_config_tabview()
        +build_ai_config_tab()
        +build_embeddings_config_tab()
        +load_config_btn()
        +save_config_btn()
    }
    
    class ConfigManager {
        +load_config(config_file: str): dict
        +save_config(config_data: dict, config_file: str): bool
        +test_llm_config()
        +test_embedding_config()
    }
    
    ConfigTab --> ConfigManager: uses
    
    note for ConfigTab "UI component that collects\nuser config settings"
    note for ConfigManager "Handles saving/loading\nconfigurations"
```

Sources: [ui/config_tab.py:35-58](), [config_manager.py:10-28]()

## LLM Model Configuration

The LLM (Large Language Model) configuration allows you to specify which AI model provider and model to use for novel generation.

### Supported LLM Providers

The system supports the following LLM providers through adapter patterns:

| Provider | Interface Format | Base URL Example | Notes |
|----------|------------------|------------------|-------|
| OpenAI | "openai" | https://api.openai.com/v1 | GPT models |
| DeepSeek | "deepseek" | https://api.deepseek.com/v1 | DeepSeek models |
| Azure OpenAI | "azure openai" | https://[endpoint].openai.azure.com/openai/deployments/[model]/chat/completions?api-version=2024-08-01-preview | Azure-hosted OpenAI |
| Azure AI | "azure ai" | https://[endpoint].services.ai.azure.com/models/chat/completions?api-version=2024-05-01-preview | Azure AI models |
| Ollama | "ollama" | http://localhost:11434/v1 | Local open-source models |
| ML Studio | "ml studio" | http://localhost:1234/v1 | Local model studio |
| Gemini | "gemini" | (Not applicable) | Google's Gemini API |
| Aliyun Bailian | "阿里云百炼" | https://dashscope.aliyuncs.com/compatible-mode/v1 | Aliyun's LLM service |
| Volcano Engine | "火山引擎" | Provider-specific | Bytedance's LLM service |
| Silicon Flow | "硅基流动" | https://api.siliconflow.cn/v1 | Silicon Flow service |

### LLM Configuration Parameters

| Parameter | Description | Default | Notes |
|-----------|-------------|---------|-------|
| API Key | Authentication key for the LLM provider | Empty | Required for most providers except some local ones |
| Base URL | Service endpoint URL | Provider-specific | Varies by provider |
| Model Name | Name of the specific model to use | Provider-specific | e.g., "gpt-4o", "deepseek-chat" |
| Temperature | Randomness of responses (0.0-2.0) | 0.7 | Lower = more deterministic |
| Max Tokens | Maximum tokens per response | 8192 | Limits response length |
| Timeout | Timeout for API requests in seconds | 600 | Prevents hanging on slow responses |

Sources: [llm_adapters.py:33-339](), [ui/config_tab.py:60-157](), [tooltips.py:5-20]()

## Embedding Model Configuration

Embedding models convert text into vector representations for semantic search and context retrieval during novel generation.

### Supported Embedding Providers

| Provider | Interface Format | Base URL Example | Notes |
|----------|------------------|------------------|-------|
| OpenAI | "openai" | https://api.openai.com/v1 | OpenAI embeddings |
| Azure OpenAI | "azure openai" | https://[endpoint].openai.azure.com/openai/deployments/[model]/embeddings?api-version=2023-05-15 | Azure-hosted OpenAI |
| Ollama | "ollama" | http://localhost:11434/api | Local embeddings |
| ML Studio | "ml studio" | http://localhost:1234/v1 | Local embedding models |
| Gemini | "gemini" | https://generativelanguage.googleapis.com/v1beta/ | Google's embedding models |
| Silicon Flow | "siliconflow" | https://api.siliconflow.cn/v1/embeddings | SiliconFlow embedding service |

### Embedding Configuration Parameters

| Parameter | Description | Default | Notes |
|-----------|-------------|---------|-------|
| Embedding API Key | Authentication key for the embedding provider | Empty | May be the same as LLM key for some providers |
| Embedding Base URL | Service endpoint URL | Provider-specific | Varies by provider |
| Embedding Model Name | Name of the embedding model | Provider-specific | e.g., "text-embedding-ada-002" |
| Retrieval Top-K | Number of similar context chunks to retrieve | 4 | Higher = more context but potentially less relevant |

Sources: [embedding_adapters.py:22-289](), [ui/config_tab.py:159-227](), [tooltips.py:21-25]()

## Configuration Storage and Testing

### Configuration File Structure

The system stores configuration in a JSON file (`config.json`) with the following structure:

```json
{
  "last_interface_format": "OpenAI",
  "last_embedding_interface_format": "OpenAI",
  "llm_configs": {
    "OpenAI": {
      "api_key": "sk-...",
      "base_url": "https://api.openai.com/v1",
      "model_name": "gpt-4o-mini",
      "temperature": 0.7,
      "max_tokens": 8192,
      "timeout": 600
    },
    "DeepSeek": {
      /* Similar structure for other LLM providers */
    }
  },
  "embedding_configs": {
    "OpenAI": {
      "api_key": "sk-...",
      "base_url": "https://api.openai.com/v1",
      "model_name": "text-embedding-ada-002",
      "retrieval_k": 4
    }
    /* Other embedding providers */
  },
  "other_params": {
    /* Novel generation parameters */
  }
}
```

### Configuration Testing

The system provides functionality to test both LLM and embedding configurations before use:

```mermaid
sequenceDiagram
    participant User
    participant ConfigUI as "Configuration UI"
    participant ConfigManager as "Config Manager"
    participant Adapter as "LLM/Embedding Adapter"
    participant AI as "AI Provider API"

    User->>ConfigUI: Enter configuration
    User->>ConfigUI: Click "Test Configuration"
    ConfigUI->>ConfigManager: test_llm_config() or test_embedding_config()
    ConfigManager->>Adapter: Create adapter with config
    
    alt Test LLM
        Adapter->>AI: invoke("Please reply 'OK'")
        AI->>Adapter: Response
    else Test Embedding
        Adapter->>AI: embed_query("Test text")
        AI->>Adapter: Vector
    end
    
    Adapter->>ConfigManager: Result
    ConfigManager->>ConfigUI: Display success/failure
    ConfigUI->>User: Show test result
```

Sources: [config_manager.py:29-79](), [ui/config_tab.py:225-226, 156-157]()

## Adapter Pattern Implementation

The system uses the adapter pattern to provide a unified interface to different AI model providers:

```mermaid
classDiagram
    class BaseLLMAdapter {
        <<abstract>>
        +invoke(prompt: str): str
    }
    
    class BaseEmbeddingAdapter {
        <<abstract>>
        +embed_documents(texts: List[str]): List[List[float]]
        +embed_query(query: str): List[float]
    }
    
    class LLMFactory {
        +create_llm_adapter(interface_format, params...): BaseLLMAdapter
    }
    
    class EmbeddingFactory {
        +create_embedding_adapter(interface_format, params...): BaseEmbeddingAdapter
    }
    
    BaseLLMAdapter <|-- OpenAIAdapter
    BaseLLMAdapter <|-- GeminiAdapter
    BaseLLMAdapter <|-- OllamaAdapter
    BaseLLMAdapter <|-- AzureOpenAIAdapter
    BaseLLMAdapter <|-- DeepSeekAdapter
    BaseLLMAdapter <|-- OtherAdapters
    
    BaseEmbeddingAdapter <|-- OpenAIEmbeddingAdapter
    BaseEmbeddingAdapter <|-- OllamaEmbeddingAdapter
    BaseEmbeddingAdapter <|-- AzureOpenAIEmbeddingAdapter
    BaseEmbeddingAdapter <|-- OtherEmbeddingAdapters
    
    LLMFactory --> BaseLLMAdapter: creates
    EmbeddingFactory --> BaseEmbeddingAdapter: creates
    
    class NovelGenerator {
        -llm_adapter: BaseLLMAdapter
        -embedding_adapter: BaseEmbeddingAdapter
    }
    
    NovelGenerator --> BaseLLMAdapter: uses
    NovelGenerator --> BaseEmbeddingAdapter: uses
```

Sources: [llm_adapters.py:33-39, 341-376](), [embedding_adapters.py:22-31, 290-313]()

## Requirements and Dependencies

To use the configuration system with all supported AI providers, ensure you have the required dependencies installed:

```
# Core dependencies
customtkinter
requests
typing-extensions

# LLM integration
openai
google-generativeai
azure-ai-inference
langchain-openai
langchain-core
langchain-community

# Storage
chromadb
```

The full list of requirements can be found in the requirements.txt file.

Sources: [requirements.txt:1-67]()

## Troubleshooting Configuration Issues

Common configuration issues and solutions:

| Issue | Possible Causes | Solution |
|-------|----------------|----------|
| Authentication errors | Invalid API key | Verify API key is correct and has necessary permissions |
| Connection timeouts | Network issues, incorrect base URL | Check network connectivity, verify base URL follows the correct format |
| Model not found | Incorrect model name | Verify the model name is correct and available for your account |
| Response too large | Max tokens set too high | Reduce max_tokens parameter to a value supported by the model |
| Base URL formatting | Incorrect URL structure | Check provider documentation for correct URL format, the system will attempt to fix common issues |

For URL formatting issues, the system has automatic URL correction:
- If URL ends with `#`, the system will use the exact URL (minus the #)
- Otherwise, it checks if the URL needs `/v1` appended automatically

Sources: [llm_adapters.py:14-31](), [embedding_adapters.py:9-20]()

## Configuration Best Practices

1. **API Security**: Never share your API keys or include them in code repositories
2. **Model Selection**: Choose appropriate models based on your needs:
   - For high-quality generation: Use advanced models like GPT-4o or DeepSeek
   - For faster, economical generation: Use smaller models like GPT-3.5 or local Ollama models
3. **Performance Tuning**:
   - Adjust temperature based on creativity needs (lower for factual, higher for creative)
   - Set max_tokens appropriate to your chapter size requirements
   - Adjust timeout based on model response time expectations
4. **Testing**: Always test your configuration before starting a full novel generation
5. **Local vs. Cloud**:
   - Local models (Ollama, ML Studio): Lower cost, no API keys, but limited capabilities
   - Cloud services: More powerful, but require API keys and have usage costs

Sources: [ui/config_tab.py:60-227](), [tooltips.py:5-37]()

---

