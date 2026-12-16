<!-- source: DeepWiki mcp.deepwiki.com · repo llmware-ai/llmware · page 4 Models · fetched 2026-11-13 -->

# Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [llmware/__init__.py](llmware/__init__.py)
- [wheel_archives/README.md](wheel_archives/README.md)
- [wheel_archives/llmware-0.4.1-py3-none-any.whl](wheel_archives/llmware-0.4.1-py3-none-any.whl)

</details>



This page provides comprehensive documentation on the model ecosystem in llmware, covering model types, integration patterns, and specialized model families. The llmware model system provides a unified interface for accessing 150+ models, including 50+ RAG-optimized models, through a central registry and loading mechanism.

The system supports diverse model implementations including local quantized models (GGUF, ONNX, OpenVINO), Hugging Face models, and API-based services. For specialized model families, see [BLING Models](#4.1), [DRAGON Models](#4.2), and [SLIM Models](#4.3).
</thinking>

## ModelCatalog Architecture

The `ModelCatalog` class serves as the central interface for all model operations in llmware, providing a unified API regardless of the underlying model implementation.

### ModelCatalog Core Architecture
```mermaid
graph TD
    subgraph "ModelCatalog Interface"
        MC["ModelCatalog"]
        MC --> LM["load_model()"]
        MC --> LAM["list_all_models()"]
        MC --> GTT["get_llm_toolkit()"]
        MC --> TTR["tool_test_run()"]
    end
    
    subgraph "_ModelRegistry"
        MR["_ModelRegistry"]
        MR --> RM["registered_models"]
        MR --> MC_CLASSES["model_classes"]
        MR --> PW["prompt_wrappers"]
        MR --> FT["function_tools"]
    end
    
    subgraph "Model Implementation Classes"
        HFG["HFGenerativeModel"]
        GGUF["GGUFGenerativeModel"]
        ONNX["ONNXGenerativeModel"]
        OV["OVGenerativeModel"]
        HFE["HFEmbeddingModel"]
        API["APIModelClass"]
    end
    
    MC --> MR
    LM --> HFG
    LM --> GGUF
    LM --> ONNX
    LM --> OV
    LM --> HFE
    LM --> API
    
    subgraph "Configuration"
        MCONF["model_configs.py"]
        GCONF["gguf_configs.py"]
        OCONF["onnx_configs.py"]
    end
    
    MR --> MCONF
    GGUF --> GCONF
    ONNX --> OCONF
```

Sources: [llmware/models.py:489-746](), [README.md:49-54]()
</old_str>
<new_str>
# Models

This page provides comprehensive documentation on the model ecosystem in llmware, covering model types, integration patterns, and specialized model families. The llmware model system provides a unified interface for accessing 150+ models, including 50+ RAG-optimized models, through a central registry and loading mechanism.

The system supports diverse model implementations including local quantized models (GGUF, ONNX, OpenVINO), Hugging Face models, and API-based services. For specialized model families, see [BLING Models](#4.1), [DRAGON Models](#4.2), and [SLIM Models](#4.3).

## ModelCatalog Architecture

The `ModelCatalog` class serves as the central interface for all model operations in llmware, providing a unified API regardless of the underlying model implementation.

### ModelCatalog Core Architecture
```mermaid
graph TD
    subgraph "ModelCatalog Interface"
        MC["ModelCatalog"]
        MC --> LM["load_model()"]
        MC --> LAM["list_all_models()"]
        MC --> GTT["get_llm_toolkit()"]
        MC --> TTR["tool_test_run()"]
    end
    
    subgraph "_ModelRegistry"
        MR["_ModelRegistry"]
        MR --> RM["registered_models"]
        MR --> MC_CLASSES["model_classes"]
        MR --> PW["prompt_wrappers"]
        MR --> FT["function_tools"]
    end
    
    subgraph "Model Implementation Classes"
        HFG["HFGenerativeModel"]
        GGUF["GGUFGenerativeModel"]
        ONNX["ONNXGenerativeModel"]
        OV["OVGenerativeModel"]
        HFE["HFEmbeddingModel"]
        API["APIModelClass"]
    end
    
    MC --> MR
    LM --> HFG
    LM --> GGUF
    LM --> ONNX
    LM --> OV
    LM --> HFE
    LM --> API
    
    subgraph "Configuration"
        MCONF["model_configs.py"]
        GCONF["gguf_configs.py"]
        OCONF["onnx_configs.py"]
    end
    
    MR --> MCONF
    GGUF --> GCONF
    ONNX --> OCONF
```

Sources: [llmware/models.py:489-746](), [README.md:49-54]()

## Model Implementation Classes

llmware supports multiple model implementation classes, each optimized for specific deployment scenarios and hardware configurations.

### Model Class Hierarchy
```mermaid
graph TD
    subgraph "BaseModel Interface"
        BM["BaseModel"]
        BM --> load_method["load()"]
        BM --> inference_method["inference()"]
        BM --> post_init_method["post_init()"]
    end
    
    subgraph "Generative Models"
        HFG["HFGenerativeModel"]
        GGUF["GGUFGenerativeModel"] 
        ONNX["ONNXGenerativeModel"]
        OV["OVGenerativeModel"]
        API_MODELS["API Models"]
    end
    
    subgraph "Embedding Models"
        HFE["HFEmbeddingModel"]
        ST["SentenceTransformerModel"]
    end
    
    subgraph "API Implementations"
        OPENAI["OpenAIModel"]
        ANTHROPIC["AnthropicModel"]
        COHERE["CohereModel"]
        GOOGLE["GoogleModel"]
    end
    
    BM --> HFG
    BM --> GGUF
    BM --> ONNX
    BM --> OV
    BM --> HFE
    BM --> ST
    
    API_MODELS --> OPENAI
    API_MODELS --> ANTHROPIC
    API_MODELS --> COHERE
    API_MODELS --> GOOGLE
```

### Model Categories and Use Cases

| Implementation | Hardware Target | Use Case | Model Examples |
|---------------|----------------|----------|----------------|
| `HFGenerativeModel` | GPU/CPU | Development, Fine-tuning | llmware/bling-phi-3 |
| `GGUFGenerativeModel` | CPU, GPU | Production, Edge deployment | bling-phi-3-gguf |
| `ONNXGenerativeModel` | CPU optimized | High throughput inference | bling-1b-onnx |
| `OVGenerativeModel` | Intel hardware | Optimized Intel inference | dragon-mistral-ov |
| `HFEmbeddingModel` | GPU/CPU | Vector embeddings | mini-lm-sbert |
| API Models | Remote | Cloud deployment | gpt-4, claude-3 |

Sources: [llmware/models.py:489-746](), [llmware/models.py:68-346]()

## Model Registry System

The `_ModelRegistry` class maintains the global catalog of available models through a structured registration system.

### Model Card Structure
```mermaid
graph LR
    subgraph "Model Card Components"
        MC["Model Card"]
        MC --> MN["model_name"]
        MC --> MF["model_family"]
        MC --> MCAT["model_category"] 
        MC --> ML["model_location"]
        MC --> CW["context_window"]
        MC --> PW["prompt_wrapper"]
        MC --> PARAMS["parameters"]
    end
    
    subgraph "Model Categories"
        MCAT --> GENLOCAL["generative_local"]
        MCAT --> GENAPI["generative_api"] 
        MCAT --> EMB["embedding"]
        MCAT --> RERANK["reranker"]
    end
    
    subgraph "Model Locations"
        ML --> HF_REPO["hf_repo"]
        ML --> LLMWARE_REPO["llmware_repo"]
        ML --> API["api"]
        ML --> LOCAL["local"]
    end
```

### ModelCatalog Core Methods

The `ModelCatalog` provides essential methods for model discovery and loading:

| Method | Purpose | Returns |
|--------|---------|---------|
| `load_model(model_name)` | Load and instantiate a model | Model instance |
| `list_all_models()` | List all registered models | List of model names |
| `get_llm_toolkit()` | Download all SLIM tools | Download status |
| `tool_test_run(tool_name)` | Test a SLIM tool | Test results |
| `list_generative_models()` | Filter generative models | List of generative models |
| `list_embedding_models()` | Filter embedding models | List of embedding models |

Sources: [llmware/models.py:489-746](), [README.md:64-81]()

## Model Families and Specializations

llmware provides several specialized model families, each optimized for specific use cases and deployment scenarios.

### Model Family Overview
```mermaid
graph TD
    subgraph "BLING Family - CPU Optimized RAG"
        BLING["BLING Models"]
        BLING --> BLING_1B["bling-1b-0.1"]
        BLING --> BLING_TINY["bling-tiny-llama-v0"]
        BLING --> BLING_PHI3["bling-phi-3"]
        BLING --> BLING_STABLE["bling-stable-lm-3b"]
    end
    
    subgraph "DRAGON Family - YI 6B Based"
        DRAGON["DRAGON Models"]
        DRAGON --> DRAGON_YI["dragon-yi-answer-tool"]
        DRAGON --> DRAGON_MISTRAL["dragon-mistral-answer-tool"]
        DRAGON --> DRAGON_LLAMA["dragon-llama-answer-tool"]
    end
    
    subgraph "SLIM Family - Function Calling"
        SLIM["SLIM Models"]
        SLIM --> SLIM_SENTIMENT["slim-sentiment-tool"]
        SLIM --> SLIM_NER["slim-ner-tool"]
        SLIM --> SLIM_EXTRACT["slim-extract-tool"]
        SLIM --> SLIM_SQL["slim-sql-tool"]
        SLIM --> SLIM_BOOLEAN["slim-boolean-tool"]
    end
    
    subgraph "Industry BERT - Domain Specific"
        INDUSTRY["Industry BERT"]
        INDUSTRY --> BERT_SEC["industry-bert-sec"]
        INDUSTRY --> BERT_INSURANCE["industry-bert-insurance"]
        INDUSTRY --> BERT_CONTRACTS["industry-bert-contracts"]
    end
```

### Model Format Availability

| Family | PyTorch/HF | GGUF | ONNX | OpenVINO | Use Case |
|--------|------------|------|------|----------|----------|
| BLING | ✓ | ✓ | ✓ | ✓ | RAG, QA, Summarization |
| DRAGON | ✓ | ✓ | ✗ | ✓ | Advanced RAG, Analysis |
| SLIM | ✗ | ✓ | ✓ | ✓ | Function Calling, Agents |
| Industry BERT | ✓ | ✗ | ✓ | ✓ | Domain Embeddings |

Sources: [README.md:415-438](), [README.md:841-846]()

## Model Loading and Configuration

The model loading process in llmware follows a standardized workflow that handles different model types transparently.

### Model Loading Workflow
```mermaid
sequenceDiagram
    participant User
    participant ModelCatalog
    participant _ModelRegistry
    participant ModelClass
    participant ModelStorage
    
    User->>ModelCatalog: load_model("bling-phi-3-gguf")
    ModelCatalog->>_ModelRegistry: lookup_model_card()
    _ModelRegistry-->>ModelCatalog: model_card with metadata
    ModelCatalog->>ModelClass: instantiate(model_card)
    ModelClass->>ModelStorage: check_local_model()
    alt Model not found locally
        ModelStorage->>ModelStorage: download_model()
    end
    ModelClass->>ModelClass: load()
    ModelClass->>ModelClass: post_init()
    ModelClass-->>User: ready model instance
```

### Configuration Parameters

Model loading accepts various configuration parameters:

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `model_name` | str | Model identifier from registry | Required |
| `api_key` | str | API key for remote models | None |
| `temperature` | float | Sampling temperature | 0.3 |
| `max_tokens` | int | Maximum output tokens | Model default |
| `sample` | bool | Enable sampling | True |
| `get_logits` | bool | Return token probabilities | False |

Sources: [llmware/models.py:219-282](), [llmware/model_configs.py:25-379]()

## Integration Patterns

llmware models integrate with other framework components through standardized patterns that enable flexible deployment scenarios.

### Integration with Core Components
```mermaid
graph TD
    subgraph "Model Integration Points"
        MC["ModelCatalog"]
        MC --> PROMPT["Prompt Integration"]
        MC --> AGENT["LLMfx Agent Integration"]
        MC --> EMB["Embedding Integration"]
    end
    
    subgraph "Prompt Integration"
        PROMPT --> load_model_method["Prompt.load_model()"]
        load_model_method --> prompt_with_source["prompt_with_source()"]
        load_model_method --> prompt_main["prompt_main()"]
    end
    
    subgraph "Agent Integration"
        AGENT --> load_tool_method["LLMfx.load_tool()"]
        load_tool_method --> exec_function_call["exec_function_call()"]
        load_tool_method --> tool_functions["sentiment(), extract(), topics()"]
    end
    
    subgraph "Embedding Integration"
        EMB --> install_embedding["Library.install_new_embedding()"]
        install_embedding --> semantic_query["Query.semantic_query()"]
    end
```

### RAG Pipeline Integration

Models integrate into RAG workflows through the `Prompt` class:

| Integration Method | Use Case | Model Types |
|-------------------|----------|-------------|
| `Prompt.load_model()` | Standard question answering | All generative models |
| `Prompt.add_source_document()` | Document-based context | RAG-optimized models |
| `Prompt.prompt_with_source()` | Context-aware generation | BLING, DRAGON models |

### Agent Workflow Integration

SLIM models integrate with the `LLMfx` agent system:

| Tool Loading Method | Function | Model Examples |
|-------------------|----------|----------------|
| `LLMfx.load_tool("sentiment")` | Sentiment analysis | slim-sentiment-tool |
| `LLMfx.load_tool("extract")` | Information extraction | slim-extract-tool |
| `LLMfx.load_tool("topics")` | Topic classification | slim-topics-tool |
| `LLMfx.load_tool("boolean")` | Boolean reasoning | slim-boolean-tool |

Sources: [llmware/models.py:81-97](), [llmware/model_configs.py:25-379]()

## Model Storage and Management

llmware implements a comprehensive model storage system that handles local caching, downloading, and version management.

### Model Storage Architecture
```mermaid
graph TD
    subgraph "Local Storage Structure"
        LLMWARE_DATA["~/llmware_data/"]
        LLMWARE_DATA --> MODEL_REPO["model_repo/"]
        MODEL_REPO --> MODEL_DIRS["Individual Model Directories"]
        
        MODEL_DIRS --> BLING_DIR["bling-phi-3-gguf/"]
        MODEL_DIRS --> SLIM_DIR["slim-sentiment-tool/"]
        MODEL_DIRS --> DRAGON_DIR["dragon-yi-answer-tool/"]
    end
    
    subgraph "Model Files"
        BLING_DIR --> GGUF_FILE["pytorch_model.gguf"]
        BLING_DIR --> CONFIG_FILE["config.json"]
        BLING_DIR --> TOKENIZER["tokenizer files"]
    end
    
    subgraph "Download Sources"
        HF_HUB["Hugging Face Hub"]
        LLMWARE_HUB["llmware Repository"]
        API_ENDPOINT["API Endpoints"]
    end
    
    HF_HUB --> MODEL_DIRS
    LLMWARE_HUB --> MODEL_DIRS
    API_ENDPOINT --> MODEL_DIRS
```

### Model Management Operations

| Operation | Method | Description |
|-----------|--------|-------------|
| Download models | `ModelCatalog.get_llm_toolkit()` | Download all SLIM tools |
| Test model | `ModelCatalog.tool_test_run()` | Run test inference |
| List local models | `ModelCatalog.list_local_models()` | Show cached models |
| Model info | `ModelCatalog.get_model_card()` | Get model metadata |

### Storage Configuration

Model storage paths are configurable through `LLMWareConfig`:

```python
from llmware.configs import LLMWareConfig

# Configure model storage path
LLMWareConfig.set_config("model_repo_path", "/custom/path")

# Configure download behavior
LLMWareConfig.set_config("use_local_dir_symlinks", False)
```

Sources: [llmware/models.py:353-416](), [llmware/configs.py:168-170]()

## Quantization and Optimization

llmware supports multiple quantization and optimization techniques to enable efficient deployment across different hardware configurations.

### Quantization Formats
```mermaid
graph LR
    subgraph "Original Models"
        PYTORCH["PyTorch Models"]
        HF_MODELS["Hugging Face Models"]
    end
    
    subgraph "Quantization Techniques"
        GGUF_QUANT["GGUF Quantization"]
        ONNX_QUANT["ONNX Optimization"]
        OV_QUANT["OpenVINO Optimization"]
    end
    
    subgraph "Quantized Outputs"
        GGUF_Q4["Q4_K_M (4-bit)"]
        GGUF_Q5["Q5_K_M (5-bit)"]
        GGUF_Q8["Q8_0 (8-bit)"]
        ONNX_OPT["ONNX Optimized"]
        OV_OPT["OpenVINO IR"]
    end
    
    PYTORCH --> GGUF_QUANT
    HF_MODELS --> GGUF_QUANT
    PYTORCH --> ONNX_QUANT
    PYTORCH --> OV_QUANT
    
    GGUF_QUANT --> GGUF_Q4
    GGUF_QUANT --> GGUF_Q5
    GGUF_QUANT --> GGUF_Q8
    ONNX_QUANT --> ONNX_OPT
    OV_QUANT --> OV_OPT
```

### Performance Characteristics

| Format | Memory Usage | Speed | Hardware | Use Case |
|--------|-------------|--------|----------|----------|
| GGUF Q4_K_M | ~2.5GB | Fast | CPU/GPU | Production deployment |
| GGUF Q8_0 | ~4GB | Medium | CPU/GPU | Balanced quality/size |
| ONNX | ~3GB | Very Fast | CPU optimized | High throughput |
| OpenVINO | ~3GB | Very Fast | Intel hardware | Intel optimization |
| PyTorch FP16 | ~6GB | Medium | GPU required | Development |

### Configuration Options

Quantization behavior is controlled through configuration classes:

```python
from llmware.configs import GGUFConfigs, ONNXConfigs

# GGUF configuration
GGUFConfigs().set_config("use_gpu", True)
GGUFConfigs().set_config("n_gpu_layers", 20)

# ONNX configuration  
ONNXConfigs().set_config("execution_provider", "CPUExecutionProvider")
```

Sources: [llmware/models.py:353-416](), [llmware/gguf_configs.py:38-59]()

## SLIM Models and Function Calling

The SLIM (Structured Language Instruction Model) family provides specialized function calling capabilities designed for agent workflows and structured output generation.

### SLIM Model Architecture
```mermaid
graph TD
    subgraph "SLIM Function Categories"
        EXTRACTION["Data Extraction"]
        ANALYSIS["Text Analysis"]
        REASONING["Logical Reasoning"]
        GENERATION["Content Generation"]
    end
    
    subgraph "Extraction Tools"
        EXTRACTION --> slim_extract["slim-extract-tool"]
        EXTRACTION --> slim_ner["slim-ner-tool"]
        EXTRACTION --> slim_topics["slim-topics-tool"]
    end
    
    subgraph "Analysis Tools"
        ANALYSIS --> slim_sentiment["slim-sentiment-tool"]
        ANALYSIS --> slim_emotions["slim-emotions-tool"]
        ANALYSIS --> slim_intent["slim-intent-tool"]
    end
    
    subgraph "Reasoning Tools"
        REASONING --> slim_boolean["slim-boolean-tool"]
        REASONING --> slim_sql["slim-sql-tool"]
        REASONING --> slim_math["slim-math-tool"]
    end
    
    subgraph "Generation Tools"
        GENERATION --> slim_summary["slim-summary-tool"]
        GENERATION --> slim_xsum["slim-xsum-tool"]
    end
```

### SLIM Function Specifications

| Tool Name | Function | Input Format | Output Format |
|-----------|----------|--------------|---------------|
| `slim-extract-tool` | Extract specific entities | Text + extraction targets | JSON with extracted values |
| `slim-sentiment-tool` | Sentiment classification | Text | JSON with sentiment + score |
| `slim-boolean-tool` | Yes/no reasoning | Text + question | JSON with boolean + explanation |
| `slim-sql-tool` | SQL generation | Natural language query | JSON with SQL statement |
| `slim-topics-tool` | Topic classification | Text | JSON with topics + categories |
| `slim-ner-tool` | Named entity recognition | Text | JSON with entities + types |

### Agent Integration Pattern

SLIM models integrate with the `LLMfx` agent system through a standardized loading pattern:

```python
from llmware.agents import LLMfx

# Initialize agent
agent = LLMfx()

# Load work content
agent.load_work("Tesla reported strong Q4 earnings...")

# Load and execute SLIM tools
agent.load_tool("sentiment")
agent.load_tool("extract") 
agent.load_tool("topics")

# Execute function calls
sentiment_result = agent.sentiment()
extract_result = agent.extract(params=["company"])
topics_result = agent.topics()
```

Sources: [llmware/models.py:122-145](), [README.md:474-517]()

## Custom Model Registration

llmware provides extensible mechanisms for registering custom models from various sources, enabling integration of new models into the catalog system.

### Custom Model Registration Methods
```mermaid
graph TD
    subgraph "Registration Methods"
        MC["ModelCatalog"]
        MC --> REG_HF["register_new_hf_generative_model()"]
        MC --> REG_GGUF["register_gguf_model()"] 
        MC --> REG_EMB["register_sentence_transformer_model()"]
        MC --> REG_API["register_api_model()"]
    end
    
    subgraph "Model Sources"
        HF_CUSTOM["Custom HuggingFace Models"]
        LOCAL_GGUF["Local GGUF Files"]
        ST_MODELS["SentenceTransformers"]
        API_SERVICES["Custom API Services"]
    end
    
    subgraph "Registration Parameters"
        MODEL_CARD["Model Card Creation"]
        MODEL_CARD --> model_name_param["model_name"]
        MODEL_CARD --> display_name_param["display_name"]
        MODEL_CARD --> context_window_param["context_window"]
        MODEL_CARD --> prompt_wrapper_param["prompt_wrapper"]
    end
    
    REG_HF --> HF_CUSTOM
    REG_GGUF --> LOCAL_GGUF
    REG_EMB --> ST_MODELS
    REG_API --> API_SERVICES
    
    REG_HF --> MODEL_CARD
    REG_GGUF --> MODEL_CARD
    REG_EMB --> MODEL_CARD
    REG_API --> MODEL_CARD
```

### Registration Examples

**Registering a Custom Hugging Face Model:**
```python
ModelCatalog().register_new_hf_generative_model(
    hf_model_name="organization/custom-model-7b",
    llmware_lookup_name="custom-model-7b",
    display_name="Custom Model 7B",
    context_window=4096,
    prompt_wrapper="human_bot",
    temperature=0.3
)
```

**Registering a Custom Embedding Model:**
```python
ModelCatalog().register_sentence_transformer_model(
    model_name="sentence-transformers/custom-embedding",
    embedding_dims=768,
    context_window=512,
    model_card_name="custom-embedding"
)
```

**Registering a Local GGUF Model:**
```python
ModelCatalog().register_gguf_model(
    model_name="custom-model-q4",
    gguf_file_path="/path/to/model.gguf",
    context_window=2048,
    prompt_wrapper="alpaca"
)
```

### Custom Model Card Structure

Custom models require a properly formatted model card:

| Field | Required | Description |
|-------|----------|-------------|
| `model_name` | Yes | Unique identifier |
| `model_family` | Yes | Implementation class |
| `model_category` | Yes | Model type category |
| `model_location` | Yes | Source location |
| `context_window` | Yes | Maximum context length |
| `prompt_wrapper` | No | Instruction format |
| `display_name` | No | Human-readable name |

Sources: [llmware/models.py:714-762](), [README.md:64-81]()

## Model Quantization and Optimization

llmware supports several quantization formats, particularly through GGUF models, which allow running large language models on consumer hardware:

- Various quantization levels (Q4_K_M, Q5_K_M, Q8_0, etc.)
- ONNX optimization for CPU inference
- OpenVINO optimization for Intel hardware

These optimizations enable running models with reduced memory footprint and improved inference speed on consumer hardware.

Sources: [llmware/models.py:353-416](). [llmware/gguf_configs.py:38-59]()

## Extending with Custom Models

The llmware model system is designed to be extensible. You can:

1. Register custom models from Hugging Face:
```python
ModelCatalog().register_new_hf_generative_model(
    hf_model_name="organization/model-name",
    llmware_lookup_name="my-custom-model",
    display_name="My Custom Model",
    context_window=4096,
    prompt_wrapper="human_bot"
)
```

2. Register custom embedding models:
```python
ModelCatalog().register_sentence_transformer_model(
    model_name="sentence-transformers/model-name",
    embedding_dims=768,
    context_window=512
)
```

3. Create custom model cards for specialized models.

Sources: [llmware/models.py:714-762](). [README.md:64-81]()

## Conclusion

The Models component in llmware provides a unified interface for working with a variety of language models. Through its catalog and registry system, it abstracts away the complexity of different model implementations, enabling seamless swapping between model types and allowing for easy extension with custom models.

The system is designed to support the full range of llmware capabilities, from RAG workflows to agent-based function calling, providing both flexibility for advanced users and simplicity for common use cases.

---

