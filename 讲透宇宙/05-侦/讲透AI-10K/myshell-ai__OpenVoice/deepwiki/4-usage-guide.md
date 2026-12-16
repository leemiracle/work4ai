<!-- source: DeepWiki mcp.deepwiki.com · repo myshell-ai/OpenVoice · page 4 Usage Guide · fetched 2026-11-19 -->

# Usage Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/QA.md](docs/QA.md)
- [docs/USAGE.md](docs/USAGE.md)
- [resources/tts-guide.png](resources/tts-guide.png)
- [resources/voice-clone-guide.png](resources/voice-clone-guide.png)

</details>



This guide provides comprehensive instructions on how to use OpenVoice for voice cloning across different scenarios. It covers basic workflows, usage patterns, and common examples to help you effectively utilize OpenVoice's capabilities. For installation instructions, see [Installation and Setup](#2), and for technical details about the system architecture, see [System Architecture](#3).

## Getting Started

OpenVoice offers multiple ways to use the system, from pre-deployed services requiring no installation to local setup for developers and researchers.

### Quick Use Options

For users who want to try OpenVoice without installation, there are pre-deployed services available for multiple languages:

- British English, American English, Indian English, Australian English
- Spanish, French, Chinese, Japanese, Korean

These services allow you to clone voices in any language and use them to speak in multiple supported languages.

Sources: [docs/USAGE.md:11-24]()

### Local Setup

For researchers and developers who want to run OpenVoice locally:

1. Install the required dependencies
2. Download the appropriate checkpoints
   - V1 checkpoints for basic functionality
   - V2 checkpoints for enhanced multilingual support
3. Set up the environment according to your platform

For detailed installation instructions, see [Installation and Setup](#2).

Sources: [docs/USAGE.md:35-47]()

## Voice Cloning Workflow

### Basic Workflow Diagram

```mermaid
graph TD
    A["Reference Audio"] --> B["Extract Speaker Embedding"]
    C["Input Text"] --> D["Generate Base Speech"]
    B --> E["Tone Color Conversion"]
    D --> E
    E --> F["Output Voice-Cloned Audio"]
    
    subgraph "Step 1: Speaker Embedding Extraction"
        A
        B
    end
    
    subgraph "Step 2: Base Speech Generation"
        C
        D
    end
    
    subgraph "Step 3: Voice Cloning"
        E
        F
    end
```

Sources: [docs/USAGE.md:49-72]()

### Step 1: Speaker Embedding Extraction

First, extract speaker embeddings from a reference audio file. This captures the voice characteristics of the speaker you want to clone.

```python
# Extract speaker embedding
from openvoice.utils.se_extractor import SpeakerEncoder
from openvoice.utils.audio_utils import load_voice

se_extractor = SpeakerEncoder('checkpoints/encoder.pt')
target_se = load_voice(se_extractor, 'path/to/reference_audio.wav')
```

**Important**: The reference audio should be clear, without background noise, and contain speech from only one person. Audio quality directly impacts cloning results.

Sources: [docs/QA.md:18-24]()

### Step 2: Base Speech Generation

Next, generate base speech from text using the BaseSpeakerTTS model:

```python
# Generate base speech
from openvoice.utils.baseline_tts import BaseSpeakerTTS

base_speaker_tts = BaseSpeakerTTS('base_speaker_model_path')
base_audio = base_speaker_tts.tts(text="Hello, this is a test.", style=0)
```

Sources: [docs/USAGE.md:53-57]()

### Step 3: Voice Cloning

Finally, transform the base speech to match the voice characteristics of the reference speaker using the ToneColorConverter:

```python
# Apply voice cloning
from openvoice.utils.tone_color_converter import ToneColorConverter

converter = ToneColorConverter('checkpoints/converter.pth')
output_audio = converter.convert(base_audio, target_se, source_se=None)
```

Sources: [docs/USAGE.md:53-59]()

## System Component Architecture

```mermaid
classDiagram
    class SpeakerEncoder {
        +load_model()
        +compute_embedding(audio)
    }
    
    class ToneColorConverter {
        +convert(source_audio, target_se, source_se)
    }
    
    class BaseSpeakerTTS {
        +tts(text, style)
        +tts_chinese(text)
        +tts_multilingual(text, language)
    }
    
    class AudioUtils {
        +load_audio()
        +save_audio()
        +load_voice()
    }
    
    SpeakerEncoder ..> AudioUtils : uses
    BaseSpeakerTTS --> AudioUtils : uses
    ToneColorConverter --> AudioUtils : uses
    ToneColorConverter ..> SpeakerEncoder : can use
```

This diagram shows the primary code entities in OpenVoice and their relationships. The three main components responsible for the voice cloning process are:

1. `SpeakerEncoder`: Extracts voice characteristics from reference audio
2. `BaseSpeakerTTS`: Generates speech from text with a base voice
3. `ToneColorConverter`: Transforms base speech to match the reference voice

Sources: [docs/USAGE.md:53-59]()

## Usage Scenarios

OpenVoice supports several usage scenarios, each with its own workflow. The diagram below illustrates these scenarios:

```mermaid
flowchart TD
    A["Reference Audio"] --> B["Speaker Embedding"]
    
    B --> C["Voice Style Control<br>(demo_part1.ipynb)"]
    B --> D["Cross-Lingual<br>Voice Cloning<br>(demo_part2.ipynb)"]
    B --> E["MeloTTS Integration<br>(demo_part3.ipynb)"]
    
    C --> F["Base Speech<br>with Style Parameter"]
    F --> G["Style-Controlled<br>Voice Clone"]
    
    D --> H["Base Speech in<br>Target Language"]
    H --> I["Cross-Lingual<br>Voice Clone"]
    
    E --> J["MeloTTS Base Speech<br>in Various Languages"]
    J --> K["Multilingual<br>Voice Clone"]
```

Sources: [docs/USAGE.md:53-71]()

### Voice Style Control

OpenVoice allows flexible control over the style of the cloned voice, including aspects like emotion and expressiveness. This functionality is demonstrated in the `demo_part1.ipynb` notebook.

```python
# Style parameter ranges from 0 to 9
# 0: neutral style, 9: most expressive style
base_audio_neutral = base_speaker_tts.tts(text="Hello, this is OpenVoice.", style=0)
base_audio_expressive = base_speaker_tts.tts(text="Hello, this is OpenVoice.", style=8)

# Convert both to the target voice
output_neutral = converter.convert(base_audio_neutral, target_se)
output_expressive = converter.convert(base_audio_expressive, target_se)
```

Sources: [docs/USAGE.md:53-54]()

### Cross-Lingual Voice Cloning

One of OpenVoice's powerful features is its ability to clone a voice in one language and use it to speak in another language. This capability is demonstrated in the `demo_part2.ipynb` notebook.

```python
# Extract embeddings from a reference voice speaking in English
english_voice_se = load_voice(se_extractor, 'english_speaker.wav')

# Generate base speech in Chinese
chinese_base = base_speaker_tts.tts_chinese(text="你好，这是 OpenVoice。")

# Convert to have the English speaker speak Chinese
output_chinese = converter.convert(chinese_base, english_voice_se)
```

**Note**: OpenVoice clones tone color but not accent. The accent is determined by the base speaker.

Sources: [docs/USAGE.md:56-57](), [docs/QA.md:14-15]()

### MeloTTS Integration (OpenVoice V2)

OpenVoice V2 integrates with MeloTTS for enhanced multilingual support, with native support for English, Spanish, French, Chinese, Japanese, and Korean. This integration is demonstrated in the `demo_part3.ipynb` notebook.

```python
# Using OpenVoice V2 with MeloTTS
from openvoice.voice_conversion.tone_color_converter import ToneColorConverter
from melotts import TTS

# Initialize MeloTTS
tts = TTS("en", "v2")

# Extract speaker embeddings
target_se = load_voice(se_extractor_v2, 'reference_audio.wav')

# Generate base speech with MeloTTS
base_audio, sr = tts.tts("Hello, this is OpenVoice version two.")

# Convert the base speech
output_audio = converter_v2.convert(base_audio, target_se)
```

Sources: [docs/USAGE.md:62-71]()

## Common Usage Examples

### Basic Voice Cloning

This example demonstrates the complete voice cloning workflow:

```python
# Step 1: Extract speaker embedding
from openvoice.utils.se_extractor import SpeakerEncoder
from openvoice.utils.audio_utils import load_voice

se_extractor = SpeakerEncoder('checkpoints/encoder.pt')
target_se = load_voice(se_extractor, 'samples/reference.wav')

# Step 2: Generate base speech
from openvoice.utils.baseline_tts import BaseSpeakerTTS

base_speaker_tts = BaseSpeakerTTS('base_speaker_model_path')
base_audio = base_speaker_tts.tts(text="OpenVoice can clone voices instantly.", style=0)

# Step 3: Apply voice cloning
from openvoice.utils.tone_color_converter import ToneColorConverter

converter = ToneColorConverter('checkpoints/converter.pth')
output_audio = converter.convert(base_audio, target_se)
```

Sources: [docs/USAGE.md:53-59]()

### Using OpenAI TTS as Base Speaker

OpenVoice can use OpenAI's TTS model as the base speaker for improved quality and language support:

```python
# Using OpenAI TTS
import openai
from openvoice.utils.audio_utils import load_audio, save_audio

# Set OpenAI API key
openai.api_key = "your_openai_api_key"

# Generate base speech with OpenAI TTS
response = openai.audio.speech.create(
    model="tts-1",
    voice="alloy",
    input="This is an example of using OpenAI TTS with OpenVoice."
)
response.stream_to_file("base_audio.wav")

# Load the base audio
base_audio = load_audio("base_audio.wav")

# Apply voice cloning
output_audio = converter.convert(base_audio, target_se)
save_audio("output_audio.wav", output_audio, sampling_rate=24000)
```

Sources: [docs/USAGE.md:56-57]()

### Batch Processing Multiple Texts

For processing multiple texts with the same reference voice:

```python
# Batch processing
import os
from openvoice.utils.audio_utils import load_audio, save_audio

# Extract speaker embedding once
target_se = load_voice(se_extractor, 'reference.wav')

# Process multiple text inputs
texts = [
    "This is the first sentence.",
    "Here is another example.",
    "Voice cloning is fascinating technology."
]

for i, text in enumerate(texts):
    # Generate base speech
    base_audio = base_speaker_tts.tts(text=text, style=0)
    
    # Apply voice cloning
    output_audio = converter.convert(base_audio, target_se)
    
    # Save the output
    save_audio(f"output_{i}.wav", output_audio, sampling_rate=24000)
```

## Running the Gradio Demo

OpenVoice provides a Gradio-based user interface for easier interaction:

```bash
python -m openvoice_app --share
```

This launches a local web interface where you can:
1. Upload reference audio
2. Enter text to be synthesized
3. Adjust voice style parameters
4. Generate and download voice-cloned audio

Sources: [docs/USAGE.md:59]()

## Troubleshooting

When using OpenVoice, you might encounter these common issues:

### Audio Quality Issues

| Issue | Solution |
|-------|----------|
| Low quality output | Ensure reference audio is clean without background noise |
| Unnatural speech | Try different style parameters (0-9) |
| Robotic voice | Use longer reference audio (at least 3-5 seconds) |

Sources: [docs/QA.md:18-24]()

### Cross-Lingual Issues

| Issue | Solution |
|-------|----------|
| Accent mismatch | Remember that OpenVoice clones tone color but not accent |
| Language support | For unsupported languages, try using OpenAI TTS as base speaker |

Sources: [docs/QA.md:14-15](), [docs/QA.md:28-30]()

### Technical Issues

| Issue | Solution |
|-------|----------|
| Silero download errors | See workaround in documentation for manually downloading |
| Installation errors | Refer to platform-specific guides in [Installation and Setup](#2) |

For more troubleshooting tips, see [Troubleshooting and FAQ](#6).

Sources: [docs/QA.md:33-39]()

## Important Notes

- OpenVoice is a technology, not a polished end-user product
- It works best with clean reference audio without background noise
- Reference audio should be at least a few seconds long and contain only one speaker
- When changing reference audio, delete the `processed` folder to ensure fresh embedding extraction

Sources: [docs/QA.md:5-9]()

---

