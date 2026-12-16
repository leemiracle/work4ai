<!-- source: DeepWiki mcp.deepwiki.com · repo PaddlePaddle/PaddleNLP · page 2 Transformer Models Framework · fetched 2026-11-19 -->

# Transformer Models Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [paddlenlp/taskflow/text2text_generation.py](paddlenlp/taskflow/text2text_generation.py)
- [paddlenlp/transformers/__init__.py](paddlenlp/transformers/__init__.py)
- [paddlenlp/transformers/artist/tokenizer.py](paddlenlp/transformers/artist/tokenizer.py)
- [paddlenlp/transformers/auto/configuration.py](paddlenlp/transformers/auto/configuration.py)
- [paddlenlp/transformers/auto/modeling.py](paddlenlp/transformers/auto/modeling.py)
- [paddlenlp/transformers/auto/processing.py](paddlenlp/transformers/auto/processing.py)
- [paddlenlp/transformers/auto/tokenizer.py](paddlenlp/transformers/auto/tokenizer.py)
- [paddlenlp/transformers/bloom/tokenizer.py](paddlenlp/transformers/bloom/tokenizer.py)
- [paddlenlp/transformers/chatglm/tokenizer.py](paddlenlp/transformers/chatglm/tokenizer.py)
- [paddlenlp/transformers/chatglm_v2/tokenizer.py](paddlenlp/transformers/chatglm_v2/tokenizer.py)
- [paddlenlp/transformers/configuration_utils.py](paddlenlp/transformers/configuration_utils.py)
- [paddlenlp/transformers/conversion_utils.py](paddlenlp/transformers/conversion_utils.py)
- [paddlenlp/transformers/convert_slow_tokenizer.py](paddlenlp/transformers/convert_slow_tokenizer.py)
- [paddlenlp/transformers/dallebart/tokenizer.py](paddlenlp/transformers/dallebart/tokenizer.py)
- [paddlenlp/transformers/feature_extraction_utils.py](paddlenlp/transformers/feature_extraction_utils.py)
- [paddlenlp/transformers/gemma/tokenizer.py](paddlenlp/transformers/gemma/tokenizer.py)
- [paddlenlp/transformers/gpt/tokenizer.py](paddlenlp/transformers/gpt/tokenizer.py)
- [paddlenlp/transformers/image_processing_utils.py](paddlenlp/transformers/image_processing_utils.py)
- [paddlenlp/transformers/llama/tokenizer.py](paddlenlp/transformers/llama/tokenizer.py)
- [paddlenlp/transformers/mamba/tokenizer.py](paddlenlp/transformers/mamba/tokenizer.py)
- [paddlenlp/transformers/model_utils.py](paddlenlp/transformers/model_utils.py)
- [paddlenlp/transformers/qwen/tokenizer.py](paddlenlp/transformers/qwen/tokenizer.py)
- [paddlenlp/transformers/tokenizer_utils.py](paddlenlp/transformers/tokenizer_utils.py)
- [paddlenlp/transformers/tokenizer_utils_base.py](paddlenlp/transformers/tokenizer_utils_base.py)
- [paddlenlp/transformers/tokenizer_utils_fast.py](paddlenlp/transformers/tokenizer_utils_fast.py)
- [paddlenlp/transformers/utils.py](paddlenlp/transformers/utils.py)
- [paddlenlp/transformers/visualglm/modeling.py](paddlenlp/transformers/visualglm/modeling.py)
- [paddlenlp/utils/env.py](paddlenlp/utils/env.py)
- [paddlenlp/utils/import_utils.py](paddlenlp/utils/import_utils.py)
- [tests/fixtures/chat_template.json](tests/fixtures/chat_template.json)
- [tests/fixtures/chat_template_with_context.json](tests/fixtures/chat_template_with_context.json)
- [tests/taskflow/test_text2text_generation.py](tests/taskflow/test_text2text_generation.py)
- [tests/transformers/auto/test_confiugration.py](tests/transformers/auto/test_confiugration.py)
- [tests/transformers/auto/test_modeling.py](tests/transformers/auto/test_modeling.py)
- [tests/transformers/auto/test_tokenizer.py](tests/transformers/auto/test_tokenizer.py)
- [tests/transformers/bert/test_tokenizer.py](tests/transformers/bert/test_tokenizer.py)
- [tests/transformers/chatglm/test_tokenizer.py](tests/transformers/chatglm/test_tokenizer.py)
- [tests/transformers/ernie/test_tokenizer.py](tests/transformers/ernie/test_tokenizer.py)
- [tests/transformers/llama/test_tokenizer.py](tests/transformers/llama/test_tokenizer.py)
- [tests/transformers/qwen/test_tokenizer.py](tests/transformers/qwen/test_tokenizer.py)
- [tests/transformers/test_chat_template.py](tests/transformers/test_chat_template.py)
- [tests/transformers/test_configuration_utils.py](tests/transformers/test_configuration_utils.py)
- [tests/transformers/test_tokenizer_common.py](tests/transformers/test_tokenizer_common.py)

</details>



The Transformer Models Framework in PaddleNLP provides the core infrastructure for working with transformer-based models. This page documents the foundational classes, their relationships, and the mechanisms that enable loading, saving, and utilizing transformer models within the PaddleNLP ecosystem.

For information about specific transformer model implementations, see [Large Language Models](#2.1), [ERNIE Model Family](#2.2), and [Other Transformer Models](#2.3).

## Core Components

The Transformer Models Framework is built around three primary base classes that provide the foundation for all transformer models in PaddleNLP:

```mermaid
graph TD
    subgraph "Core Classes"
        PretrainedModel["PretrainedModel"]
        PretrainedTokenizer["PretrainedTokenizer"]
        PretrainedConfig["PretrainedConfig"]
    end

    subgraph "Auto Classes"
        AutoModel["AutoModel"]
        AutoTokenizer["AutoTokenizer"]
        AutoConfig["AutoConfig"]
    end

    subgraph "Mixins"
        GenerationMixin["GenerationMixin"]
        ConversionMixin["ConversionMixin"]
    end

    PretrainedModel --> GenerationMixin
    PretrainedModel --> ConversionMixin
    
    AutoModel --> PretrainedModel
    AutoTokenizer --> PretrainedTokenizer
    AutoConfig --> PretrainedConfig
```

Sources:
- [paddlenlp/transformers/model_utils.py:972-980](paddlenlp/transformers/model_utils.py:972-980)
- [paddlenlp/transformers/tokenizer_utils.py:70-78](paddlenlp/transformers/tokenizer_utils.py:70-78)
- [paddlenlp/transformers/configuration_utils.py:326-372](paddlenlp/transformers/configuration_utils.py:326-372)
- [paddlenlp/transformers/__init__.py:16-18](paddlenlp/transformers/__init__.py:16-18)

### Base Classes

#### PretrainedModel

`PretrainedModel` is the foundational class for all transformer model implementations in PaddleNLP. It inherits from `paddle.nn.Layer` and includes the necessary methods for loading pretrained weights, saving models, and performing inference.

Key features:
- Loading pretrained weights from local files or Hugging Face Hub
- Saving model weights and configurations
- Supporting sequence generation (via `GenerationMixin`)
- Handling model conversion (via `ConversionMixin`)
- Managing distributed training and inference

Sources:
- [paddlenlp/transformers/model_utils.py:972-1420](paddlenlp/transformers/model_utils.py:972-1420)

#### PretrainedTokenizer

`PretrainedTokenizer` serves as the base class for all tokenizers in PaddleNLP. It provides methods for converting text to token IDs and vice versa, handling special tokens, and preparing inputs for model processing.

Key features:
- Text tokenization and detokenization
- Vocabulary management
- Special token handling
- Input preparation (padding, truncation, etc.)
- Chat template support for conversational models

Sources:
- [paddlenlp/transformers/tokenizer_utils.py:70-780](paddlenlp/transformers/tokenizer_utils.py:70-780)
- [paddlenlp/transformers/tokenizer_utils_base.py:222-407](paddlenlp/transformers/tokenizer_utils_base.py:222-407)

#### PretrainedConfig

`PretrainedConfig` is the base configuration class for all transformer models. It stores model architecture parameters and provides methods for loading and saving these configurations.

Key features:
- Configuration loading and saving
- Attribute validation and conversion
- Support for various model architectures and hyperparameters

Sources:
- [paddlenlp/transformers/configuration_utils.py:326-600](paddlenlp/transformers/configuration_utils.py:326-600)

## Auto Classes System

The Auto Classes system provides a convenient way to instantiate the appropriate model, tokenizer, or configuration class based on a pretrained model name or path. This allows users to work with different model architectures using a consistent interface.

```mermaid
flowchart TD
    subgraph "Auto Classes Workflow"
        start["User calls AutoModel.from_pretrained('model-name')"]
        lookup["Lookup model name in mapping"]
        resolve["Resolve to specific model class"]
        instantiate["Instantiate specific model"]
        end_node["Return model instance"]
    end
    
    start --> lookup
    lookup --> resolve
    resolve --> instantiate
    instantiate --> end_node

    subgraph "Mapping Examples"
        BERT["'bert' → BertModel"]
        GPT["'gpt' → GPTModel"]
        LLAMA["'llama' → LlamaModel"]
        ERNIE["'ernie' → ErnieModel"]
    end

    lookup --> BERT
    lookup --> GPT
    lookup --> LLAMA
    lookup --> ERNIE
```

Sources:
- [paddlenlp/transformers/auto/modeling.py:399-468](paddlenlp/transformers/auto/modeling.py:399-468)
- [paddlenlp/transformers/auto/tokenizer.py:335-511](paddlenlp/transformers/auto/tokenizer.py:335-511)
- [paddlenlp/transformers/auto/configuration.py:339-403](paddlenlp/transformers/auto/configuration.py:339-403)

### AutoModel

`AutoModel` automatically instantiates the appropriate model class based on the provided pretrained model name or path. It supports various model types and provides a unified interface for working with different architectures.

Key features:
- Automatic model class selection
- Support for different model tasks (e.g., sequence classification, token classification)
- Configuration-based model initialization

Sources:
- [paddlenlp/transformers/auto/modeling.py:399-468](paddlenlp/transformers/auto/modeling.py:399-468)

### AutoTokenizer

`AutoTokenizer` automatically instantiates the appropriate tokenizer class based on the provided pretrained model name or path. This enables seamless tokenization for different model architectures.

Key features:
- Automatic tokenizer class selection
- Support for fast tokenizers (when available)
- Consistent tokenization interface across model types

Sources:
- [paddlenlp/transformers/auto/tokenizer.py:335-511](paddlenlp/transformers/auto/tokenizer.py:335-511)

### AutoConfig

`AutoConfig` automatically instantiates the appropriate configuration class based on the provided pretrained model name or path. This ensures that models are initialized with the correct architecture parameters.

Key features:
- Automatic configuration class selection
- Support for custom configuration options
- Configuration validation and normalization

Sources:
- [paddlenlp/transformers/auto/configuration.py:339-403](paddlenlp/transformers/auto/configuration.py:339-403)

## Model Loading and Initialization

The framework provides a standardized mechanism for loading and initializing transformer models.

```mermaid
flowchart TD
    start["AutoModel.from_pretrained(pretrained_model_name_or_path)"]
    check_local["Check if local path"]
    check_hf["Check if model from Hugging Face Hub"]
    check_builtin["Check if built-in model name"]
    get_config["Get model configuration"]
    instantiate["Instantiate model class"]
    load_weights["Load model weights"]
    end_node["Return initialized model"]
    
    start --> check_local
    check_local -- Yes --> get_config
    check_local -- No --> check_hf
    check_hf -- Yes --> get_config
    check_hf -- No --> check_builtin
    check_builtin --> get_config
    get_config --> instantiate
    instantiate --> load_weights
    load_weights --> end_node
    
    subgraph "Weight Loading Process"
        check_sharded["Check if weights are sharded"]
        load_safetensors["Load from safetensors format"]
        load_paddle["Load from paddle format"]
        convert_weights["Convert weights if needed"]
        set_state_dict["Set model state dict"]
    end
    
    load_weights --> check_sharded
    check_sharded -- Sharded --> load_sharded
    check_sharded -- Not Sharded --> load_unified
    load_sharded["Load sharded weights"] --> convert_weights
    load_unified["Load unified weights"] --> format_check
    format_check["Check file format"] --> load_safetensors
    format_check --> load_paddle
    load_safetensors --> convert_weights
    load_paddle --> convert_weights
    convert_weights --> set_state_dict
```

Sources:
- [paddlenlp/transformers/model_utils.py:417-493](paddlenlp/transformers/model_utils.py:417-493)
- [paddlenlp/transformers/model_utils.py:721-807](paddlenlp/transformers/model_utils.py:721-807)
- [paddlenlp/transformers/auto/modeling.py:278-346](paddlenlp/transformers/auto/modeling.py:278-346)

### Tokenizer System

The tokenizer system in PaddleNLP supports various tokenization algorithms and provides a unified interface for working with different tokenizers.

```mermaid
graph TD
    subgraph "Tokenizer Hierarchy"
        PretrainedTokenizer["PretrainedTokenizer"]
        BPETokenizer["BPETokenizer"]
        WordPiece["WordPiece Tokenizers<br>(BERT, ERNIE, etc.)"]
        SentencePiece["SentencePiece Tokenizers<br>(LLAMA, T5, etc.)"]
        TikToken["TikToken Tokenizers<br>(QWen, etc.)"]
        
        PretrainedTokenizer --> BPETokenizer
        PretrainedTokenizer --> WordPiece
        PretrainedTokenizer --> SentencePiece
        PretrainedTokenizer --> TikToken
    end
    
    subgraph "Tokenization Process"
        text["Input Text"]
        tokenize["Tokenize"]
        convert["Convert to IDs"]
        prepare["Prepare Input Features"]
        model_input["Model Input"]
        
        text --> tokenize
        tokenize --> convert
        convert --> prepare
        prepare --> model_input
    end
```

Sources:
- [paddlenlp/transformers/tokenizer_utils.py:70-780](paddlenlp/transformers/tokenizer_utils.py:70-780)
- [paddlenlp/transformers/gpt/tokenizer.py:57-701](paddlenlp/transformers/gpt/tokenizer.py:57-701)
- [paddlenlp/transformers/llama/tokenizer.py:31-157](paddlenlp/transformers/llama/tokenizer.py:31-157)
- [paddlenlp/transformers/qwen/tokenizer.py:56-93](paddlenlp/transformers/qwen/tokenizer.py:56-93)

## Specific Tokenizer Implementations

PaddleNLP provides implementations for various tokenization algorithms to support different model architectures.

### WordPiece Tokenizers

Used by models like BERT, ERNIE, and other BERT-derived architectures. These tokenizers split words into subwords based on a predefined vocabulary.

Example: `BertTokenizer`

Sources:
- [paddlenlp/transformers/bert/tokenizer.py](paddlenlp/transformers/bert/tokenizer.py)

### SentencePiece Tokenizers

Used by models like LLAMA, T5, and others. These tokenizers use the SentencePiece algorithm for subword tokenization.

Example: `LlamaTokenizer`

Sources:
- [paddlenlp/transformers/llama/tokenizer.py:31-157](paddlenlp/transformers/llama/tokenizer.py:31-157)

### ChatGLM Tokenizers

Specialized tokenizers for ChatGLM models. They use a combination of techniques to handle both English and Chinese text.

Example: `ChatGLMTokenizer`

Sources:
- [paddlenlp/transformers/chatglm/tokenizer.py:26-156](paddlenlp/transformers/chatglm/tokenizer.py:26-156)
- [paddlenlp/transformers/chatglm_v2/tokenizer.py:19-130](paddlenlp/transformers/chatglm_v2/tokenizer.py:19-130)

### TikToken Tokenizers

Used by models like QWen. These tokenizers use the TikToken algorithm for efficient tokenization.

Example: `QWenTokenizer`

Sources:
- [paddlenlp/transformers/qwen/tokenizer.py:56-93](paddlenlp/transformers/qwen/tokenizer.py:56-93)

## Utility Mixins

The framework includes several mixins that provide additional functionality to transformer models.

### GenerationMixin

Provides text generation capabilities to transformer models, including beam search, sampling, and other decoding strategies.

Sources:
- [paddlenlp/transformers/__init__.py:77-77](paddlenlp/transformers/__init__.py:77-77)

### ConversionMixin

Facilitates model conversion between different frameworks (e.g., PyTorch to Paddle).

Sources:
- [paddlenlp/transformers/conversion_utils.py:60-95](paddlenlp/transformers/conversion_utils.py:60-95)
- [paddlenlp/transformers/__init__.py:18-18](paddlenlp/transformers/__init__.py:18-18)

## Chat Templates

To support conversational models, PaddleNLP includes a chat template system that formats conversations for different model architectures.

```mermaid
graph TD
    subgraph "Chat Template System"
        ChatTemplate["ChatTemplate"]
        apply_chat_template["apply_chat_template()"]
        render_conversation["render_conversation()"]
        render_system["render_system()"]
        
        ChatTemplate --> apply_chat_template
        ChatTemplate --> render_conversation
        ChatTemplate --> render_system
    end
    
    subgraph "Usage Flow"
        conversation["User Conversation"]
        format["Format with Template"]
        tokenize["Tokenize"]
        model_input["Model Input"]
        
        conversation --> format
        format --> tokenize
        tokenize --> model_input
    end
```

Sources:
- [paddlenlp/transformers/tokenizer_utils.py:517-626](paddlenlp/transformers/tokenizer_utils.py:517-626)
- [paddlenlp/transformers/tokenizer_utils.py:626-746](paddlenlp/transformers/tokenizer_utils.py:626-746)

## Usage Examples

### Loading a Model and Tokenizer

```python
from paddlenlp.transformers import AutoModel, AutoTokenizer

# Load model and tokenizer
model = AutoModel.from_pretrained("bert-base-uncased")
tokenizer = AutoTokenizer.from_pretrained("bert-base-uncased")

# Tokenize text
inputs = tokenizer("Hello, world!", return_tensors="pd")

# Forward pass
outputs = model(**inputs)
```

### Fine-tuning a Model

```python
from paddlenlp.transformers import AutoModelForSequenceClassification, AutoTokenizer

# Load model and tokenizer for sequence classification
model = AutoModelForSequenceClassification.from_pretrained("bert-base-uncased", num_classes=2)
tokenizer = AutoTokenizer.from_pretrained("bert-base-uncased")

# Prepare inputs
inputs = tokenizer(["I love PaddleNLP!", "This is terrible."], padding=True, return_tensors="pd")
labels = paddle.to_tensor([1, 0])

# Forward pass with labels
loss = model(**inputs, labels=labels).loss

# Backward pass and update
loss.backward()
optimizer.step()
```

### Generating Text with a Language Model

```python
from paddlenlp.transformers import AutoModelForCausalLM, AutoTokenizer

# Load model and tokenizer
model = AutoModelForCausalLM.from_pretrained("gpt2-en")
tokenizer = AutoTokenizer.from_pretrained("gpt2-en")

# Tokenize prompt
inputs = tokenizer("Once upon a time", return_tensors="pd")

# Generate text
outputs = model.generate(**inputs, max_length=50, num_beams=5)

# Decode generated text
generated_text = tokenizer.decode(outputs[0], skip_special_tokens=True)
print(generated_text)
```

## Conclusion

The Transformer Models Framework in PaddleNLP provides a comprehensive infrastructure for working with transformer-based models. With its unified interfaces for models, tokenizers, and configurations, it makes it easy to use and customize a wide range of transformer architectures for various NLP tasks.

---

