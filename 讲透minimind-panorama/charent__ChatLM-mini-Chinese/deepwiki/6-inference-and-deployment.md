<!-- source: DeepWiki mcp.deepwiki.com · repo charent/ChatLM-mini-Chinese · page 6 Inference and Deployment · fetched 2026-11-26 -->

# Inference and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [model/infer.py](model/infer.py)

</details>



This page provides an overview of the model inference system and deployment options available in the ChatLM-mini-Chinese project. It covers how to load models, generate text responses, and deploy the model through different interfaces. For more detailed information about specific components, refer to the pages on [ChatBot Implementation](#6.1), [Command Line Interface](#6.2), and [API Service](#6.3).

## System Overview

The inference system in ChatLM-mini-Chinese is designed to be lightweight and efficient, allowing the model to run on consumer-grade hardware with minimal memory requirements. The 0.2B parameter model can be loaded in half-precision (float16) with as little as 512MB of VRAM, making it accessible for users with older or less powerful GPUs.

The system provides both streaming and non-streaming text generation capabilities and supports various decoding strategies through the `ChatBot` class, which serves as the primary interface for model inference.

```mermaid
graph TB
    subgraph ModelLoading["Model Loading"]
        HFHub["HuggingFace Hub"] -->|from_pretrained| Model["ChatLM-mini-Chinese"]
        ModelScope["ModelScope"] -->|snapshot_download| LocalPath["Local Path"]
        LocalPath -->|from_pretrained| Model
        SafeTensors["Safetensors File"] -->|load_model| Model
    end
    
    subgraph ChatBot["ChatBot Class"]
        Model --> TextToTextModel["TextToTextModel"]
        Tokenizer["PreTrainedTokenizerFast"] --> TextToTextModel
        TextToTextModel --> StreamChat["stream_chat Method"]
        TextToTextModel --> Chat["chat Method"]
    end
    
    subgraph Interfaces["User Interfaces"]
        CLIDemo["cli_demo.py"] --> ChatBot
        APIDemo["api_demo.py"] --> ChatBot
    end
    
    subgraph GenerationMethods["Generation Methods"]
        StreamChat --> GreedySearch["Greedy Search"]
        Chat --> BeamSearch["Beam Search"]
        Chat --> Sampling["Sampling"]
        Chat --> ContrastiveSearch["Contrastive Search"]
    end
```

Sources:
- [model/infer.py]()
- [README.md:381-414]()

## Model Loading Options

The ChatLM-mini-Chinese model can be loaded in several ways, depending on the source of the model files and available computational resources:

```mermaid
flowchart TD
    Start([Initialize ChatBot]) --> CheckType{"Check Model Path Type"}
    CheckType -->|Directory| FromPretrained["Load with from_pretrained"]
    CheckType -->|Safetensors| LoadSafetensors["Load with load_model"]
    CheckType -->|PyTorch Checkpoint| LoadCheckpoint["Load with load_state_dict"]
    CheckType -->|Load Failed| AccelerateLoad["Load with accelerate"]
    
    FromPretrained --> ModelLoaded([Model Loaded])
    LoadSafetensors --> ModelLoaded
    LoadCheckpoint --> ModelLoaded
    AccelerateLoad --> ModelLoaded
    
    ModelLoaded --> MoveToDevice["Move Model to Device"]
    MoveToDevice --> CreateStreamer["Create TextIteratorStreamer"]
    CreateStreamer --> Ready([ChatBot Ready])
```

The system supports multiple loading methods:

1. **From HuggingFace Hub**: Direct loading using `AutoModelForSeq2SeqLM.from_pretrained()`
2. **From ModelScope**: Using `snapshot_download` followed by `from_pretrained`
3. **From Local Directory**: Loading saved model files with `from_pretrained`
4. **From Safetensors File**: Using `load_model` from the safetensors library
5. **Fallback Method**: If standard loading fails, the system uses Accelerate's memory-efficient loading

Here's a simplified loading example from the README:

```python
from transformers import AutoTokenizer, AutoModelForSeq2SeqLM
import torch

model_id = 'charent/ChatLM-mini-Chinese'

# Alternative: Load from ModelScope
# from modelscope import snapshot_download
# model_id = snapshot_download(model_id, cache_dir='./model_save')

device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')

tokenizer = AutoTokenizer.from_pretrained(model_id)
model = AutoModelForSeq2SeqLM.from_pretrained(model_id, trust_remote_code=True).to(device)
```

Sources:
- [model/infer.py:18-71]()
- [README.md:151-182]()

## ChatBot Class

The core of the inference system is the `ChatBot` class, which encapsulates model loading, tokenization, and text generation functionality. It is initialized with an `InferConfig` object that specifies the model directory and maximum sequence length.

```python
class ChatBot:
    def __init__(self, infer_config: InferConfig) -> None:
        # Initialize tokenizer
        # Load model using appropriate method
        # Set up TextIteratorStreamer for streaming generation
```

The `ChatBot` class handles the complexity of model initialization and provides a simple interface for generating text responses.

Sources:
- [model/infer.py:18-71]()

## Text Generation Methods

The `ChatBot` class provides two primary methods for generating text:

### Stream Chat

The `stream_chat` method enables token-by-token streaming generation, which creates a more responsive user experience by displaying text as it's being generated:

```python
def stream_chat(self, input_txt: str) -> TextIteratorStreamer:
    '''
    Stream generation that returns a TextIteratorStreamer object
    which can be iterated to get tokens as they're generated
    Only supports greedy search
    '''
```

This method:
1. Encodes the input text with the EOS token
2. Converts the encoded input to tensors and moves them to the appropriate device
3. Sets up generation parameters including the TextIteratorStreamer
4. Starts generation in a separate thread to avoid blocking
5. Returns the streamer, which can be iterated to get generated tokens

Sources:
- [model/infer.py:72-92]()

### Regular Chat

The `chat` method provides complete text generation in a single call:

```python
def chat(self, input_txt: Union[str, list[str]]) -> Union[str, list[str]]:
    '''
    Non-streaming generation that supports various search methods
    such as beam search, beam sample, etc.
    '''
```

This method:
1. Accepts either a single string or a list of strings as input
2. Encodes all inputs with the EOS token
3. Performs batch generation with the specified search type (default: greedy)
4. Decodes the output tokens to text
5. Returns the complete generated text

Sources:
- [model/infer.py:94-121]()

## Generation Process

The text generation process in ChatLM-mini-Chinese involves several steps that differ between streaming and regular generation:

```mermaid
sequenceDiagram
    participant User
    participant ChatBot
    participant TextToTextModel["my_generate()"]
    participant Tokenizer
    
    User->>ChatBot: Input Text
    ChatBot->>Tokenizer: Encode Input + [EOS]
    Tokenizer-->>ChatBot: input_ids, attention_mask
    
    alt Stream Chat
        ChatBot->>TextToTextModel: Generate with Streamer
        activate TextToTextModel
        TextToTextModel-->>ChatBot: Start Generation Thread
        deactivate TextToTextModel
        ChatBot-->>User: Return Streamer
        loop Until Complete
            User->>ChatBot: Iterate Streamer
            ChatBot->>TextToTextModel: Get Next Token
            TextToTextModel-->>ChatBot: Next Token
            ChatBot-->>User: Yield Token
        end
    else Regular Chat
        ChatBot->>TextToTextModel: my_generate(search_type)
        activate TextToTextModel
        TextToTextModel-->>ChatBot: Generated Output IDs
        deactivate TextToTextModel
        ChatBot->>Tokenizer: Batch Decode
        Tokenizer-->>ChatBot: Decoded Text
        ChatBot-->>User: Return Complete Text
    end
```

Sources:
- [model/infer.py:72-121]()

## Deployment Options

ChatLM-mini-Chinese provides two main deployment interfaces:

### Command Line Interface (CLI)

The CLI provides an interactive chat experience in the terminal. To use it:

```bash
python cli_demo.py
```

By default, the CLI uses stream generation for a more responsive experience. The implementation can be configured to use different search methods for generation.

Sources:
- [README.md:395-398]()

### API Service

The API service provides an HTTP endpoint for integrating the model with other applications:

```bash
python api_demo.py
```

Once running, the API can be accessed using HTTP requests:

```bash
curl --location '127.0.0.1:8812/api/chat' \
--header 'Content-Type: application/json' \
--header 'Authorization: Bearer Bearer' \
--data '{
    "input_txt": "感冒了要怎么办"
}'
```

The API service allows the model to be integrated with web applications, chatbots, or other software systems.

Sources:
- [README.md:400-414]()

## Downstream Task Fine-Tuning

While primarily a chat model, ChatLM-mini-Chinese can be fine-tuned for specific downstream tasks while retaining its general dialogue capabilities. The project demonstrates this with an information extraction task that extracts triplets from text.

The process involves:
1. Preparing task-specific data in prompt-response format
2. Fine-tuning the model using the SFT training script
3. Evaluating the fine-tuned model on the specific task

For example, the model was fine-tuned for triplet extraction with results comparable to specialized models:

| Model | F1 Score | Precision | Recall |
|-------|----------|-----------|--------|
| ChatLM-Chinese-0.2B fine-tuned | 0.74 | 0.75 | 0.73 |
| Traditional deep learning model | 0.80 | 0.79 | 80.1 |
| ChatLM-Chinese-0.2B w/o pre-training | 0.51 | 0.53 | 0.49 |

The fine-tuned model maintains its general chat capabilities while gaining task-specific skills.

Sources:
- [README.md:416-440]()

## Performance Considerations

ChatLM-mini-Chinese is optimized for efficiency:

- Only 0.2B parameters (approximately 210M with shared weights)
- Requires as little as 512MB VRAM for inference in half-precision
- Can run on consumer-grade hardware with limited resources
- Supports both CPU and GPU inference

This makes the model accessible for users without high-end hardware while still providing reasonable dialogue capabilities.

Sources:
- [README.md:10-13]()
- [README.md:381-382]()

## Summary

The inference and deployment system in ChatLM-mini-Chinese offers:

1. Flexible model loading options supporting multiple sources and formats
2. Both streaming and regular text generation methods
3. Support for various decoding strategies
4. Simple deployment through CLI and API interfaces
5. Efficient resource utilization enabling use on consumer hardware
6. Ability to fine-tune for downstream tasks while maintaining general dialogue capabilities

These features make ChatLM-mini-Chinese a versatile and accessible model for various applications, from interactive chatbots to specialized text processing tasks.

---

