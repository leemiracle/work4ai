<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen-Audio · page 5 Usage Guide · fetched 2026-11-18 -->

# Usage Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [TUTORIAL.md](TUTORIAL.md)

</details>



This guide provides comprehensive instructions for using the Qwen-Audio models for various audio understanding tasks. It covers both basic and advanced usage patterns, including how to initialize models, process audio inputs, conduct multi-turn conversations, and perform specialized audio tasks.

For installation instructions, see [Installation Guide](#4). For detailed tutorials on specific tasks, see the [Tutorials](#6) section.

## Model Options

Qwen-Audio provides two main models that serve different purposes:

1. **Qwen-Audio**: The base pre-trained model for audio understanding tasks
2. **Qwen-Audio-Chat**: A model fine-tuned for conversational interactions

```mermaid
flowchart TD
    A["Qwen-Audio"] --> B["Qwen-Audio-Chat"]
    
    subgraph "Model Capabilities"
        C["ASR"]
        D["Translation"]
        E["Captioning"]
        F["Classification"]
        G["Q&A"]
        H["Timestamp Recognition"]
    end
    
    A --> C & D & E & F & G & H
    B --> C & D & E & F & G & H
    
    style A stroke-width:2px
    style B stroke-width:3px
    style C stroke-width:1px
    style D stroke-width:1px
    style E stroke-width:1px
    style F stroke-width:1px
    style G stroke-width:1px
    style H stroke-width:1px
```

Sources: [README.md:45-49]()

## Basic Usage

### Using with Transformers

Qwen-Audio and Qwen-Audio-Chat can be used with the Hugging Face Transformers library. Below are the basic steps for initializing and using the models.

#### Initializing Qwen-Audio-Chat

```python
from transformers import AutoModelForCausalLM, AutoTokenizer
from transformers.generation import GenerationConfig
import torch

# Optional: Set seed for reproducibility
torch.manual_seed(1234)

# Initialize tokenizer
tokenizer = AutoTokenizer.from_pretrained("Qwen/Qwen-Audio-Chat", trust_remote_code=True)

# Initialize model (default GPU)
model = AutoModelForCausalLM.from_pretrained("Qwen/Qwen-Audio-Chat", 
                                            device_map="cuda", 
                                            trust_remote_code=True).eval()
```

Sources: [README.md:494-514]()

#### Using Qwen-Audio-Chat for Conversations

```python
# First turn
query = tokenizer.from_list_format([
    {'audio': 'path/to/audio.flac'},  # Local path or URL
    {'text': 'what does the person say?'},
])
response, history = model.chat(tokenizer, query=query, history=None)

# Second turn (using conversation history)
response, history = model.chat(tokenizer, 'Follow-up question', history=history)
```

Sources: [README.md:519-531]()

#### Using Qwen-Audio Base Model

```python
from transformers import AutoModelForCausalLM, AutoTokenizer
import torch

tokenizer = AutoTokenizer.from_pretrained("Qwen/Qwen-Audio", trust_remote_code=True)
model = AutoModelForCausalLM.from_pretrained("Qwen/Qwen-Audio", 
                                            device_map="cuda", 
                                            trust_remote_code=True).eval()

# Process audio input
audio_url = "path/to/audio.flac"
sp_prompt = "<|startoftranscription|><|en|><|transcribe|><|en|><|notimestamps|><|wo_itn|>"
query = f"<audio>{audio_url}</audio>{sp_prompt}"
audio_info = tokenizer.process_audio(query)
inputs = tokenizer(query, return_tensors='pt', audio_info=audio_info)
inputs = inputs.to(model.device)
pred = model.generate(**inputs, audio_info=audio_info)
response = tokenizer.decode(pred.cpu()[0], skip_special_tokens=False, audio_info=audio_info)
```

Sources: [README.md:538-569]()

### Using with ModelScope

If you prefer using ModelScope, you can follow these steps:

```python
from modelscope import snapshot_download, AutoModelForCausalLM, AutoTokenizer
import torch

model_id = 'qwen/Qwen-Audio-Chat'
revision = 'master'

# Download model
model_dir = snapshot_download(model_id, revision=revision)

# Initialize tokenizer and model
tokenizer = AutoTokenizer.from_pretrained(model_dir, trust_remote_code=True)
if not hasattr(tokenizer, 'model_dir'):
    tokenizer.model_dir = model_dir
model = AutoModelForCausalLM.from_pretrained(model_dir, 
                                            device_map="auto", 
                                            trust_remote_code=True).eval()

# Use the model as with Transformers
query = tokenizer.from_list_format([
    {'audio': 'path/to/audio.flac'},
    {'text': 'what does the person say?'},
])
response, history = model.chat(tokenizer, query=query, history=None)
```

Sources: [README.md:590-623]()

## Input Processing Flow

The following diagram shows how audio and text inputs are processed through the Qwen-Audio system:

```mermaid
flowchart LR
    A["Audio Input"] --> B["tokenizer.process_audio()"]
    C["Text Input"] --> D["tokenizer.from_list_format()"]
    B --> E["Tokenized Inputs"]
    D --> E
    E --> F["model.chat() / model.generate()"]
    F --> G["Response Text"]
    
    style A stroke-width:2px
    style B stroke-width:2px
    style C stroke-width:2px
    style D stroke-width:2px
    style E stroke-width:2px
    style F stroke-width:2px
    style G stroke-width:2px
```

Sources: [README.md:519-531](), [README.md:553-558]()

## Conversational Flow

For multi-turn conversations with Qwen-Audio-Chat, the system maintains context through a conversation history:

```mermaid
sequenceDiagram
    participant User
    participant Tokenizer as "tokenizer.from_list_format()"
    participant Model as "model.chat()"
    
    User->>Tokenizer: Audio + Text Query
    Tokenizer->>Model: Tokenized Input (history=None)
    Model->>User: Response, history
    
    User->>Model: Follow-up Query (with history)
    Model->>User: Response with context, updated history
    
    User->>Model: Another Query (with updated history)
    Model->>User: Response with full context, final history
    
    style Tokenizer stroke-width:2px
    style Model stroke-width:2px
```

Sources: [README.md:519-531](), [TUTORIAL.md:46-60]()

## Advanced Usage Options

### Hardware Configuration Options

Qwen-Audio supports different precision formats to optimize for various hardware:

| Configuration | Code Example | Recommended For | Notes |
|---------------|--------------|-----------------|-------|
| BF16 Precision | `model = AutoModelForCausalLM.from_pretrained("Qwen/Qwen-Audio-Chat", device_map="auto", trust_remote_code=True, bf16=True)` | A100, H100, RTX3060, RTX3070 | Saves memory |
| FP16 Precision | `model = AutoModelForCausalLM.from_pretrained("Qwen/Qwen-Audio-Chat", device_map="auto", trust_remote_code=True, fp16=True)` | V100, P100, T4 | Saves memory |
| CPU Only | `model = AutoModelForCausalLM.from_pretrained("Qwen/Qwen-Audio-Chat", device_map="cpu", trust_remote_code=True)` | Systems without GPU | Requires ~32GB RAM |
| CUDA (Default) | `model = AutoModelForCausalLM.from_pretrained("Qwen/Qwen-Audio-Chat", device_map="cuda", trust_remote_code=True)` | Systems with GPU | Requires ~24GB VRAM |

Sources: [README.md:507-514]()

## Task-Specific Usage Patterns

### Speech Recognition and Translation

To perform basic speech recognition:

```python
query = tokenizer.from_list_format([
    {'audio': 'path/to/speech.mp3'},
    {'text': 'Recognize the speech'},
])
response, history = model.chat(tokenizer, query=query, history=None)
```

Sources: [TUTORIAL.md:71-76]()

### Sound Understanding and Environmental Audio

For recognizing and reasoning about environmental sounds:

```python
query = tokenizer.from_list_format([
    {'audio': 'path/to/sound.mp3'},
    {'text': 'What is this sound? What might have caused it?'},
])
response, history = model.chat(tokenizer, query=query, history=None)
```

Sources: [TUTORIAL.md:121-126]()

### Music Analysis

For analyzing musical content:

```python
query = tokenizer.from_list_format([
    {'audio': 'path/to/music.wav'},
    {'text': 'What instruments do you hear? Describe the mood of this music.'},
])
response, history = model.chat(tokenizer, query=query, history=None)
```

Sources: [TUTORIAL.md:161-166]()

### Multi-Audio Processing

Qwen-Audio-Chat can process multiple audio inputs in a single query:

```python
query = tokenizer.from_list_format([
    {'audio': 'path/to/first_audio.wav'},
    {'audio': 'path/to/second_audio.wav'},
    {'text': 'Compare these two audio samples. How are they different?'},
])
response, history = model.chat(tokenizer, query=query, history=None)
```

Sources: [TUTORIAL.md:194-200]()

### Speech Grounding (Timestamp Extraction)

Qwen-Audio-Chat can locate specific words or phrases within an audio file and provide timestamps:

```python
query = tokenizer.from_list_format([
    {'audio': 'path/to/speech.wav'},
    {'text': 'Find the word "example" in this audio'},
])
response, history = model.chat(tokenizer, query=query, history=None)
# Response will include timestamps like: "The word 'example' starts at <|2.33|> seconds and ends at <|3.26|> seconds."
```

Sources: [TUTORIAL.md:245-251]()

## Web UI Demo

For a more interactive experience, you can use the provided web UI demo:

```bash
pip install -r requirements_web_demo.txt
python web_demo_audio.py
```

Then open the provided URL in your browser to interact with the model through a graphical interface.

Sources: [README.md:642-653]()

## Performance Considerations

- Qwen-Audio models perform best with audio clips under 30 seconds in length
- For longer audio, consider splitting it into smaller segments
- BF16 or FP16 precision can significantly reduce memory requirements on compatible hardware
- Multi-turn conversations maintain context but require more memory as the history grows

Sources: [README.md:492]()

## API Overview

Here's a summary of the key functions and methods for using Qwen-Audio:

```mermaid
classDiagram
    class AutoTokenizer {
        +from_pretrained(model_name, trust_remote_code)
        +from_list_format(list_data)
        +process_audio(query)
    }
    
    class AutoModelForCausalLM {
        +from_pretrained(model_name, device_map, trust_remote_code)
        +chat(tokenizer, query, history)
        +generate(inputs, audio_info)
    }
    
    AutoTokenizer -- AutoModelForCausalLM : works with >
    
    style AutoTokenizer stroke-width:2px
    style AutoModelForCausalLM stroke-width:2px
```

Sources: [README.md:494-514](), [README.md:552-558]()

## Supported Languages and Audio Types

Qwen-Audio-Chat supports multiple languages and audio types:

| Category | Supported Types |
|----------|----------------|
| Languages | English, Chinese (including dialects), Japanese, Korean, German, Spanish, Italian |
| Audio Types | Human Speech, Environmental Sounds, Music, Songs |
| Tasks | Speech Recognition, Translation, Captioning, Classification, Question & Answer, Timestamp Recognition |

Sources: [README.md:31-36](), [TUTORIAL.md:65-69]()

With this guide, you should be able to effectively use Qwen-Audio models for a wide range of audio understanding tasks. For more specific examples and detailed tutorials, refer to the [Tutorials](#6) section.

---

