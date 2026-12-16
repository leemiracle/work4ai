<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen2-Audio · page 3 Usage Guide · fetched 2026-11-18 -->

# Usage Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_CN.md](README_CN.md)

</details>



This document provides detailed instructions for using Qwen2-Audio models to process and analyze audio inputs. It covers the different interaction modes, usage patterns, and practical examples for implementing audio processing capabilities in your applications.

For installation instructions, please refer to [Installation & Setup](#2). For details about model architecture and capabilities, see [Overview](#1) and [Model Architecture](#1.1).

## 1. Key Concepts

Qwen2-Audio supports two primary interaction modes:

1. **Voice Chat Mode**: Users can interact with the model using voice input only, without any text input.
2. **Audio Analysis Mode**: Users can provide both audio and text instructions to analyze audio content.

The system works with two model variants:

- **Qwen2-Audio-7B**: Base model
- **Qwen2-Audio-7B-Instruct**: Instruction-tuned model optimized for chat and analysis tasks

```mermaid
flowchart TD
    subgraph "Interaction Modes"
        VC["Voice Chat Mode"]
        AA["Audio Analysis Mode"]
    end

    subgraph "Processing Pipeline"
        Load["Load Model\n(AutoProcessor & Model)"]
        Format["Format Conversation\n(apply_chat_template)"]
        Process["Process Audio & Text\n(processor)"]
        Generate["Generate Response\n(model.generate)"]
        Decode["Decode Output\n(processor.batch_decode)"]
    end

    User(["User"]) --> VC
    User --> AA
    
    VC --> Load
    AA --> Load
    Load --> Format
    Format --> Process
    Process --> Generate
    Generate --> Decode
    Decode --> Response["Response to User"]
    Response --> User
```

Sources: [README.md:76-224](), [README_CN.md:77-224]()

## 2. Basic Setup

Before using Qwen2-Audio, ensure you have installed the necessary dependencies:

```python
# Install latest transformers from source
pip install git+https://github.com/huggingface/transformers
# Install required audio processing libraries
pip install librosa
```

To set up the model and processor:

```python
from transformers import Qwen2AudioForConditionalGeneration, AutoProcessor

# For the instruction-tuned model
processor = AutoProcessor.from_pretrained("Qwen/Qwen2-Audio-7B-Instruct")
model = Qwen2AudioForConditionalGeneration.from_pretrained("Qwen/Qwen2-Audio-7B-Instruct", device_map="auto")

# For the base model
# processor = AutoProcessor.from_pretrained("Qwen/Qwen2-Audio-7B")
# model = Qwen2AudioForConditionalGeneration.from_pretrained("Qwen/Qwen2-Audio-7B", device_map="auto")
```

Sources: [README.md:70-73](), [README.md:90-91](), [README_CN.md:70-74]()

## 3. Voice Chat Mode

In Voice Chat mode, users can provide voice input without accompanying text. The model processes the audio and generates appropriate text responses.

### Usage Flow

```mermaid
sequenceDiagram
    participant User
    participant Processor as "AutoProcessor"
    participant Model as "Qwen2AudioForConditionalGeneration"
    
    User->>Processor: Provide audio input
    Note over Processor: Load and process audio files
    Processor->>Processor: Apply chat template
    Processor->>Model: Send processed inputs
    Model->>Model: Generate response
    Model->>Processor: Return generated IDs
    Processor->>User: Decode and return text response
```

Sources: [README.md:83-120](), [README_CN.md:84-121]()

### Example

```python
from io import BytesIO
from urllib.request import urlopen
import librosa
from transformers import Qwen2AudioForConditionalGeneration, AutoProcessor

processor = AutoProcessor.from_pretrained("Qwen/Qwen2-Audio-7B-Instruct")
model = Qwen2AudioForConditionalGeneration.from_pretrained("Qwen/Qwen2-Audio-7B-Instruct", device_map="auto")

# Define a conversation with audio inputs
conversation = [
    {"role": "user", "content": [
        {"type": "audio", "audio_url": "path/to/your/audio1.wav"},
    ]},
    {"role": "assistant", "content": "Previous response if available, otherwise omit this turn"},
    {"role": "user", "content": [
        {"type": "audio", "audio_url": "path/to/your/audio2.wav"},
    ]},
]

# Apply the chat template
text = processor.apply_chat_template(conversation, add_generation_prompt=True, tokenize=False)

# Prepare audio inputs
audios = []
for message in conversation:
    if isinstance(message["content"], list):
        for ele in message["content"]:
            if ele["type"] == "audio":
                # Load audio data
                audio_data = librosa.load(
                    ele['audio_url'],  # Replace with your actual audio loading code
                    sr=processor.feature_extractor.sampling_rate
                )[0]
                audios.append(audio_data)

# Process inputs
inputs = processor(text=text, audios=audios, return_tensors="pt", padding=True)
inputs.input_ids = inputs.input_ids.to("cuda")  # Move to GPU if available

# Generate response
generate_ids = model.generate(**inputs, max_length=256)
generate_ids = generate_ids[:, inputs.input_ids.size(1):]  # Remove prompt from output

# Decode response
response = processor.batch_decode(generate_ids, skip_special_tokens=True, clean_up_tokenization_spaces=False)[0]
print(response)
```

Sources: [README.md:93-120](), [README_CN.md:94-121]()

## 4. Audio Analysis Mode

In Audio Analysis mode, users can provide both audio and text to analyze the audio content. This mode is useful for asking specific questions about audio clips.

### Usage Flow

```mermaid
flowchart TD
    subgraph "Input Preparation"
        Audio["Audio Input"]
        Text["Text Question/Instruction"]
        ConvFormat["Format as Conversation"]
    end
    
    subgraph "Processing Pipeline"
        ProcessorObj["processor object\n(AutoProcessor instance)"]
        ModelObj["model object\n(Qwen2AudioForConditionalGeneration)"]
        
        Chat["apply_chat_template()"]
        LoadAudio["librosa.load()"]
        Process["processor()\ntext and audios"]
        Generate["model.generate()"]
        Decode["processor.batch_decode()"]
    end
    
    Audio --> LoadAudio
    Text --> ConvFormat
    ConvFormat --> Chat
    LoadAudio --> Process
    Chat --> Process
    
    Process --> Generate
    Generate --> Decode
    Decode --> Response["Text Response"]
```

Sources: [README.md:123-168](), [README_CN.md:124-168]()

### Example

```python
from io import BytesIO
from urllib.request import urlopen
import librosa
from transformers import Qwen2AudioForConditionalGeneration, AutoProcessor

processor = AutoProcessor.from_pretrained("Qwen/Qwen2-Audio-7B-Instruct")
model = Qwen2AudioForConditionalGeneration.from_pretrained("Qwen/Qwen2-Audio-7B-Instruct", device_map="auto")

# Define a conversation with both audio and text inputs
conversation = [
    {'role': 'system', 'content': 'You are a helpful assistant.'}, 
    {"role": "user", "content": [
        {"type": "audio", "audio_url": "path/to/your/audio.mp3"},
        {"type": "text", "text": "What's that sound?"},
    ]},
    {"role": "assistant", "content": "Previous response if available, otherwise omit this turn"},
    {"role": "user", "content": [
        {"type": "text", "text": "Follow-up question about the audio?"},
    ]},
]

# Apply the chat template
text = processor.apply_chat_template(conversation, add_generation_prompt=True, tokenize=False)

# Prepare audio inputs
audios = []
for message in conversation:
    if isinstance(message["content"], list):
        for ele in message["content"]:
            if ele["type"] == "audio":
                # Load audio data
                audio_data = librosa.load(
                    ele['audio_url'],  # Replace with your actual audio loading code
                    sr=processor.feature_extractor.sampling_rate
                )[0]
                audios.append(audio_data)

# Process inputs
inputs = processor(text=text, audios=audios, return_tensors="pt", padding=True)
inputs.input_ids = inputs.input_ids.to("cuda")  # Move to GPU if available

# Generate response
generate_ids = model.generate(**inputs, max_length=256)
generate_ids = generate_ids[:, inputs.input_ids.size(1):]  # Remove prompt from output

# Decode response
response = processor.batch_decode(generate_ids, skip_special_tokens=True, clean_up_tokenization_spaces=False)[0]
print(response)
```

Sources: [README.md:133-168](), [README_CN.md:134-168]()

## 5. Batch Processing

Qwen2-Audio supports processing multiple conversations simultaneously, which can improve throughput for applications that need to handle multiple audio inputs.

### Usage Flow

```mermaid
flowchart TD
    subgraph "Input Preparation"
        Conv1["Conversation 1"]
        Conv2["Conversation 2"]
        ConvN["Conversation N..."]
    end
    
    subgraph "Batch Processing"
        ApplyChatTemplate["processor.apply_chat_template()\nFor each conversation"]
        CollectAudios["Collect all audio samples"]
        ProcessBatch["processor()\nWith text list and audio list"]
        GenerateBatch["model.generate()"]
        DecodeBatch["processor.batch_decode()"]
    end
    
    Conv1 --> ApplyChatTemplate
    Conv2 --> ApplyChatTemplate
    ConvN --> ApplyChatTemplate
    
    Conv1 --> CollectAudios
    Conv2 --> CollectAudios
    ConvN --> CollectAudios
    
    ApplyChatTemplate --> ProcessBatch
    CollectAudios --> ProcessBatch
    ProcessBatch --> GenerateBatch
    GenerateBatch --> DecodeBatch
    DecodeBatch --> Responses["Multiple Responses"]
```

Sources: [README.md:171-224](), [README_CN.md:172-224]()

### Example

```python
from io import BytesIO
from urllib.request import urlopen
import librosa
from transformers import Qwen2AudioForConditionalGeneration, AutoProcessor

processor = AutoProcessor.from_pretrained("Qwen/Qwen2-Audio-7B-Instruct")
model = Qwen2AudioForConditionalGeneration.from_pretrained("Qwen/Qwen2-Audio-7B-Instruct", device_map="auto")

# Define multiple conversations
conversation1 = [
    {"role": "user", "content": [
        {"type": "audio", "audio_url": "path/to/audio1.mp3"},
        {"type": "text", "text": "What's that sound?"},
    ]}
]

conversation2 = [
    {"role": "user", "content": [
        {"type": "audio", "audio_url": "path/to/audio2.flac"},
        {"type": "text", "text": "What does the person say?"},
    ]},
]

conversations = [conversation1, conversation2]

# Apply chat template to each conversation
text = [processor.apply_chat_template(conversation, add_generation_prompt=True, tokenize=False) 
        for conversation in conversations]

# Collect all audio samples from all conversations
audios = []
for conversation in conversations:
    for message in conversation:
        if isinstance(message["content"], list):
            for ele in message["content"]:
                if ele["type"] == "audio":
                    audio_data = librosa.load(
                        ele['audio_url'],  # Replace with your actual audio loading code
                        sr=processor.feature_extractor.sampling_rate
                    )[0]
                    audios.append(audio_data)

# Process batch inputs
inputs = processor(text=text, audios=audios, return_tensors="pt", padding=True)
inputs.input_ids = inputs.input_ids.to("cuda")  # Move to GPU if available

# Generate batch responses
generate_ids = model.generate(**inputs, max_length=256)
generate_ids = generate_ids[:, inputs.input_ids.size(1):]  # Remove prompt from output

# Decode batch responses
responses = processor.batch_decode(generate_ids, skip_special_tokens=True, clean_up_tokenization_spaces=False)
for i, response in enumerate(responses):
    print(f"Response {i+1}: {response}")
```

Sources: [README.md:181-223](), [README_CN.md:182-223]()

## 6. Working with the Base Model

The base model (Qwen2-Audio-7B) can be used for general audio processing tasks without the instruction-following capabilities of the instruction-tuned model. It uses a different prompt format than the chat model.

### Usage Flow

```mermaid
flowchart LR
    Audio["Audio Input"] --> LoadAudio["librosa.load()"]
    
    subgraph "Base Model Pipeline"
        BasePrompt["Special Token Format\n<|audio_bos|><|AUDIO|><|audio_eos|>"]
        Process["processor()"]
        BaseModel["Qwen2-Audio-7B Model"]
        Generate["model.generate()"]
        Decode["processor.batch_decode()"]
    end
    
    LoadAudio --> Process
    BasePrompt --> Process
    Process --> Generate
    Generate --> Decode
    Decode --> Response["Text Output"]
```

Sources: [README.md:225-243](), [README_CN.md:224-242]()

### Example

```python
from io import BytesIO
from urllib.request import urlopen
import librosa
from transformers import AutoProcessor, Qwen2AudioForConditionalGeneration

# Load base model
model = Qwen2AudioForConditionalGeneration.from_pretrained("Qwen/Qwen2-Audio-7B", device_map="auto")
processor = AutoProcessor.from_pretrained("Qwen/Qwen2-Audio-7B")

# Define prompt with special tokens for the base model
prompt = "<|audio_bos|><|AUDIO|><|audio_eos|>Generate the caption in English:"

# Load audio
audio, sr = librosa.load("path/to/your/audio.mp3", sr=processor.feature_extractor.sampling_rate)

# Process inputs
inputs = processor(text=prompt, audios=audio, return_tensors="pt")
inputs.input_ids = inputs.input_ids.to("cuda")  # Move to GPU if available

# Generate response
generated_ids = model.generate(**inputs, max_length=256)
generated_ids = generated_ids[:, inputs.input_ids.size(1):]  # Remove prompt from output

# Decode response
response = processor.batch_decode(generated_ids, skip_special_tokens=True, clean_up_tokenization_spaces=False)[0]
print(response)
```

Sources: [README.md:232-242](), [README_CN.md:231-241]()

## 7. Best Practices

1. **Audio Length**: Qwen2-Audio models perform best with audio clips under 30 seconds.

2. **Audio Format**: The model can handle various audio formats (WAV, MP3, FLAC, etc.) but ensure the audio is properly loaded with the correct sampling rate.

3. **Conversation Context**: When using the instruction-tuned model, you can include previous turns in the conversation for better context awareness.

4. **Memory Efficiency**: For long conversations or batch processing, consider using device_map="auto" to automatically manage GPU memory.

5. **Input Processing**: Always use the processor from the same model version to ensure compatibility.

6. **Generation Parameters**: You can customize the generation process by adding parameters to model.generate() such as:
   ```python
   generate_ids = model.generate(
       **inputs, 
       max_length=512,  # Longer responses if needed
       temperature=0.7,  # Control randomness (lower is more deterministic)
       do_sample=True,  # Enable sampling for more diverse outputs
       top_p=0.9         # Nucleus sampling parameter
   )
   ```

Sources: [README.md:80](), [README_CN.md:80]()

## 8. Conversation Data Format

Qwen2-Audio uses a structured format for conversations that follows the ChatML standard:

```python
# Basic structure
conversation = [
    {"role": "system", "content": "System message (optional)"},
    {"role": "user", "content": [...]},  # User turn
    {"role": "assistant", "content": "..."},  # Assistant turn
    # More turns can follow...
]

# User content can be:
# 1. Audio only
{"role": "user", "content": [
    {"type": "audio", "audio_url": "path/to/audio.wav"}
]}

# 2. Audio with text
{"role": "user", "content": [
    {"type": "audio", "audio_url": "path/to/audio.wav"},
    {"type": "text", "text": "What's in this audio?"}
]}

# 3. Text only
{"role": "user", "content": [
    {"type": "text", "text": "Follow-up question?"}
]}
```

Sources: [README.md:93-101](), [README.md:134-147](), [README_CN.md:94-102](), [README_CN.md:135-148]()

The conversation format is processed using the `processor.apply_chat_template()` method, which converts it to the format expected by the model.

---

