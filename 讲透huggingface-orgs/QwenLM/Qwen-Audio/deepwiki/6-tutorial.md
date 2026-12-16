<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen-Audio · page 6 Tutorial · fetched 2026-11-18 -->

# Tutorial

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [TUTORIAL.md](TUTORIAL.md)
- [TUTORIAL_zh.md](TUTORIAL_zh.md)

</details>



## Purpose and Scope

This tutorial provides step-by-step guidance for using Qwen-Audio-Chat to perform common audio understanding tasks. It covers the initialization process and demonstrates the model's capabilities across speech recognition, translation, environmental sound understanding, music analysis, multi-audio processing, and speech grounding (timestamp extraction).

For installation instructions, please refer to the [Installation Guide](#4). For comprehensive usage details beyond these tutorials, see the [Usage Guide](#5).

## Initialization

Before using Qwen-Audio-Chat for any audio understanding task, you must initialize the tokenizer and model:

```python
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer
from transformers.generation import GenerationConfig

# Optional: Set seed for reproducible results
# torch.manual_seed(1234)

tokenizer = AutoTokenizer.from_pretrained("Qwen/Qwen-Audio-Chat", trust_remote_code=True)

model = AutoModelForCausalLM.from_pretrained("Qwen/Qwen-Audio-Chat", 
                                             device_map="cuda", 
                                             trust_remote_code=True).eval()
model.generation_config = GenerationConfig.from_pretrained("Qwen/Qwen-Audio-Chat", 
                                                          trust_remote_code=True)
```

The `tokenizer` is responsible for preprocessing audio-text mixed inputs, while the `model` handles the actual inference process.

Sources: [TUTORIAL.md:4-19]()

## General Workflow

The diagram below illustrates the typical workflow when using Qwen-Audio-Chat:

```mermaid
sequenceDiagram
    participant User
    participant Tokenizer as "tokenizer.from_list_format()"
    participant Model as "model.chat()"
    
    User->>Tokenizer: Create query with audio/text
    Note over Tokenizer: Process audio and tokenize input
    Tokenizer->>Model: Pass tokenized query
    Note over Model: Generate response
    Model->>User: Return response and history
    
    User->>Tokenizer: Create follow-up query
    Tokenizer->>Model: Pass query + previous history
    Note over Model: Generate contextualized response
    Model->>User: Return updated response and history
```

This workflow demonstrates how the system maintains conversation context across multiple turns.

Sources: [TUTORIAL.md:22-62]()

## Audio Understanding Tasks

Qwen-Audio-Chat can perform various audio understanding tasks. The diagram below shows the main task categories and their relationship to the model's processing pipeline:

```mermaid
flowchart TD
    AudioInput["Audio Input"]
    TextInput["Text Input (Query)"]
    
    subgraph "Input Processing"
        AudioInput --> Tokenizer["tokenizer.from_list_format()"]
        TextInput --> Tokenizer
    end
    
    subgraph "Model Processing"
        Tokenizer --> ModelChat["model.chat()"]
    end
    
    subgraph "Task Categories"
        ModelChat --> SpeechRec["Speech Recognition<br>& Translation"]
        ModelChat --> SoundUnderstand["Sound Understanding<br>& Scene Recognition"]
        ModelChat --> MusicAnalysis["Music Analysis"]
        ModelChat --> MultiAudio["Multi-Audio<br>Processing"]
        ModelChat --> SpeechGrounding["Speech Grounding<br>(Timestamp Extraction)"]
    end
    
    SpeechRec --> Output["Text Response"]
    SoundUnderstand --> Output
    MusicAnalysis --> Output
    MultiAudio --> Output
    SpeechGrounding --> Output
```

Let's explore each of these capabilities with practical examples.

Sources: [TUTORIAL.md:22-285]()

## Speech Recognition and Translation

Qwen-Audio-Chat can transcribe speech from audio files in multiple languages and provide translations.

### Basic Speech Recognition

```python
query = tokenizer.from_list_format([
    {'audio': 'path_to_audio_file.flac'},
    {'text': 'what is that sound?'},
])
response, history = model.chat(tokenizer, query=query, history=None)
print(response)
```

Example output:
```
The sound is of a man speaking, in English, saying, "mister quilter is the apostle of the middle classes and we are glad to welcome his gospel".
```

### Multilingual Support

Qwen-Audio-Chat supports speech recognition in:
- English
- Chinese (including dialects)
- Japanese
- Korean
- German
- Spanish
- Italian

Example with Spanish audio:
```python
query = tokenizer.from_list_format([
    {'audio': 'path_to_spanish_audio.mp3'},
    {'text': 'Recognize the speech'},
])
response, history = model.chat(tokenizer, query=query, history=None)
print(response)
```

Sources: [TUTORIAL.md:64-113]()

## Sound Understanding and Scene Recognition

Qwen-Audio-Chat can identify and analyze environmental sounds, providing context and recommendations.

```python
query = tokenizer.from_list_format([
    {'audio': 'path_to_sound_file.mp3'},
    {'text': 'What is it?'},
])
response, history = model.chat(tokenizer, query=query, history=None)
print(response)
```

For sounds like breaking glass, the model can provide situational suggestions:

```python
query = tokenizer.from_list_format([
    {'audio': 'path_to_breaking_glass.mp3'},
    {'text': 'Recognize the sound information and assume that the sound is happening around the user. Please provide the user with some handling suggestions.'},
])
response, history = model.chat(tokenizer, query=query, history=None)
print(response)
```

Sources: [TUTORIAL.md:115-154]()

## Music Analysis

Qwen-Audio-Chat can analyze music, identify instruments, and provide detailed appreciation and recommendations.

```python
query = tokenizer.from_list_format([
    {'audio': 'path_to_music_file.wav'},
    {'text': 'what is the instrument?'},
])
response, history = model.chat(tokenizer, query=query, history=None)
print(response)
```

For more detailed analysis:

```python
response, history = model.chat(
    tokenizer, 
    query="Describe the music in detail and give me some recommendations for similar music.", 
    history=history
)
print(response)
```

Sources: [TUTORIAL.md:155-185]()

## Multi-Audio Processing

A unique feature of Qwen-Audio-Chat is its ability to process multiple audio inputs in a single query.

```mermaid
flowchart LR
    Audio1["First Audio"]
    Audio2["Second Audio"]
    Query["Text Query"]
    
    Audio1 --> Tokenizer["tokenizer.from_list_format()"]
    Audio2 --> Tokenizer
    Query --> Tokenizer
    
    Tokenizer --> ModelChat["model.chat()"]
    ModelChat --> Response["Comparative Analysis/Response"]
```

### Comparing Emotional Tones

```python
query = tokenizer.from_list_format([
    {'audio': 'path_to_first_audio.wav'},
    {'audio': 'path_to_second_audio.wav'},
    {'text': 'Is there any difference in the emotions of these two audio?'},
])
response, history = model.chat(tokenizer, query=query, history=None)
print(response)
```

### Creative Content Generation

You can provide different types of audio and ask the model to create content based on them:

```python
query = tokenizer.from_list_format([
    {'audio': 'path_to_glass_breaking.mp3'},
    {'audio': 'path_to_speech.wav'},
    {'text': 'based on these two audio, write a story'},
])
response, history = model.chat(tokenizer, query=query, history=None)
print(response)
```

Sources: [TUTORIAL.md:186-237]()

## Speech Grounding

Qwen-Audio-Chat can locate specific words or phrases within audio and provide their timestamp information.

### Finding Specific Words

```python
query = tokenizer.from_list_format([
    {'audio': 'path_to_speech_file.wav'},
    {'text': 'Find the word "companionless"'},
])
response, history = model.chat(tokenizer, query=query, history=None)
print(response)
```

Example output:
```
The word "companionless" starts at <|6.28|> seconds and ends at <|7.15|> seconds.
```

### Semantic Grounding

You can also ask the model to locate words based on semantic understanding:

```python
query = tokenizer.from_list_format([
    {'text': 'find the person name'},
])
response, history = model.chat(tokenizer, query=query, history=history)
print(response)
```

Example output:
```
The person name "shelley's" is mentioned. "shelley's" starts at <|3.79|> seconds and ends at <|4.33|> seconds.
```

Verification can be done with ffmpeg:
```bash
ffmpeg -i input_audio.wav -ss 3.79 -to 4.33 output_segment.wav
```

Sources: [TUTORIAL.md:238-285]()

## Task Capabilities Table

The following table summarizes the audio understanding tasks that Qwen-Audio-Chat can perform:

| Task Type | Description | Example Query |
|-----------|-------------|---------------|
| Speech Recognition | Transcribe spoken content | "Recognize the speech" |
| Speech Translation | Translate spoken content | "Translate this speech to English" |
| Emotion Analysis | Identify emotional tone | "What is the speaker's emotion?" |
| Environmental Sound Recognition | Identify sounds in the environment | "What is this sound?" |
| Contextual Recommendations | Provide suggestions based on sounds | "What should I do if I hear this sound?" |
| Music Instrument Identification | Identify musical instruments | "What instrument is playing?" |
| Music Analysis | Analyze musical characteristics | "Describe this music in detail" |
| Multi-Audio Comparison | Compare different audio inputs | "What's the difference between these sounds?" |
| Timestamp Extraction | Find specific words in audio | "Find the start time of the word X" |
| Semantic Grounding | Find elements by meaning | "Find the person name in this audio" |
| Creative Content Generation | Create content based on audio cues | "Write a story based on these sounds" |

Sources: [TUTORIAL.md:1-285](), [TUTORIAL_zh.md:1-286]()

The tutorials presented here demonstrate the fundamental capabilities of Qwen-Audio-Chat. For more specific use cases, refer to the dedicated tutorial pages for [Speech Recognition and Translation](#6.1), [Sound Understanding and Scene Recognition](#6.2), [Music Analysis](#6.3), [Multi-Audio Processing](#6.4), and [Speech Grounding](#6.5).

---

