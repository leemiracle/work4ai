<!-- source: DeepWiki mcp.deepwiki.com · repo Kedreamix/Linly-Talker · page 5 Automatic Speech Recognition (ASR) · fetched 2026-11-12 -->

# Automatic Speech Recognition (ASR)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- ASR/FunASR.py
- ASR/OmniSenseVoice.py
- ASR/Whisper.py
- ASR/__init__.py
- ASR/requirements_OmniSenseVoice.txt
- ASR/requirements_funasr.txt
- LLM/Gemini.py

</details>



## Purpose and Scope

This document details the Automatic Speech Recognition (ASR) component of the Linly-Talker system. The ASR module is responsible for converting spoken language into text, enabling the digital human to understand and process user speech input. This document covers the supported ASR models, their implementation details, and integration within the larger system architecture.

For information about how ASR interacts with other components, see [System Architecture](#2).

## ASR in System Architecture

The ASR component sits between the user input and the Large Language Model (LLM) in the processing pipeline. When users provide voice input, the ASR system converts it to text, which is then passed to the LLM for response generation.

```mermaid
graph TD
    subgraph "User Interaction Flow"
        User(("User")) -->|"Voice Input"| Audio["Audio Data"]
        Audio --> ASR["ASR Component"]
        ASR -->|"Transcribed Text"| LLM["LLM Component"]
        LLM -->|"Generated Response"| TTS["TTS Component"]
        TTS -->|"Audio Output"| TFG["Talking Face Generation"]
        TFG -->|"Animated Response"| User
    end
    
    classDef component stroke-width:2px;
    class ASR,LLM,TTS,TFG component;
```

Sources: [ASR/__init__.py:1-9]()

## Supported ASR Models

The Linly-Talker system integrates three primary ASR models, each with different capabilities and performance characteristics:

```mermaid
graph TD
    subgraph "ASR Component Architecture"
        AudioInput["Audio Input"] --> ASRModule["ASR Module"]
        
        ASRModule --> WhisperImpl["WhisperASR"]
        ASRModule --> FunASRImpl["FunASR"]
        ASRModule --> OmniImpl["OmniSenseVoice"]
        
        WhisperImpl --> WhisperModel["Whisper Model\n(OpenAI)"]
        FunASRImpl --> FunASRModel["FunASR Model\n(Alibaba DAMO Academy)"]
        OmniImpl --> OmniModel["OmniSenseVoice Model\n(SenseVoiceSmall)"]
        
        WhisperModel --> TextOutput["Transcribed Text Output"]
        FunASRModel --> TextOutput
        OmniModel --> TextOutput
    end
```

Sources: [ASR/__init__.py:1-9](), [ASR/Whisper.py:10-118](), [ASR/FunASR.py:16-44](), [ASR/OmniSenseVoice.py:5-18]()

### 1. WhisperASR

WhisperASR implements OpenAI's Whisper model, which is a general-purpose speech recognition system trained on a diverse multilingual and multitask dataset.

#### Implementation Details

The `WhisperASR` class provides a wrapper around the OpenAI Whisper model with the following features:

- **Constructor**: Takes a model path parameter that points to the Whisper model file
- **Multilingual Support**: Includes a comprehensive dictionary mapping 98 language codes to their full names
- **Performance Tracking**: Uses the `calculate_time` decorator to measure transcription performance

```python
class WhisperASR:
    def __init__(self, model_path):
        self.LANGUAGES = { /* 98 language mappings */ }
        self.model = whisper.load_model(model_path)

    @calculate_time
    def transcribe(self, audio_file):
        result = self.model.transcribe(audio_file)
        return result["text"]
```

Sources: [ASR/Whisper.py:10-119]()

### 2. FunASR

FunASR implements Alibaba DAMO Academy's speech recognition system, which includes ASR, Voice Activity Detection (VAD), and punctuation models.

#### Implementation Details

The `FunASR` class provides access to the Alibaba FunASR model with these features:

- **Model Loading**: Automatically checks for local model files or downloads models from ModelScope
- **Component Models**: 
  - Main ASR model (Paraformer)
  - VAD model for voice activity detection
  - Punctuation model for adding punctuation to transcribed text
- **Performance Tracking**: Uses the `calculate_time` decorator for performance measurement

```python
class FunASR:
    def __init__(self) -> None:
        # Define custom model paths
        model_path = "FunASR/speech_seaco_paraformer_large_asr_nat-zh-cn-16k-common-vocab8404-pytorch"
        vad_model_path = "FunASR/speech_fsmn_vad_zh-cn-16k-common-pytorch"
        punc_model_path = "FunASR/punc_ct-transformer_zh-cn-common-vocab272727-pytorch"
        
        # Check if local models exist
        model_exists = os.path.exists(model_path)
        vad_model_exists = os.path.exists(vad_model_path)
        punc_model_exists = os.path.exists(punc_model_path)
        
        # Load or download models
        self.model = AutoModel(
            model=model_path if model_exists else "paraformer-zh",
            vad_model=vad_model_path if vad_model_exists else "fsmn-vad",
            punc_model=punc_model_path if punc_model_exists else "ct-punc-c",
        )
```

Sources: [ASR/FunASR.py:16-38]()

### 3. OmniSenseVoice

OmniSenseVoice provides a more recent ASR system with additional features like language detection and text normalization.

#### Implementation Details

The `OmniSenseVoice` class implements the following features:

- **Model Loading**: Uses the `OmniSenseVoiceSmall` model from the omnisense package
- **Quantization Support**: Can use quantized models for improved performance on resource-constrained systems
- **Device Selection**: Automatically detects CUDA availability for GPU acceleration
- **Advanced Options**:
  - Language selection with auto-detection
  - Text normalization options (`withitn` or `woitn`)
  - Timestamp generation capabilities

```python
class OmniSenseVoice:
    def __init__(self, quantize) -> None:
        self.model = OmniSenseVoiceSmall("iic/SenseVoiceSmall", 
                                        quantize=quantize, 
                                        device_id = "0" if torch.cuda.is_available() else "-1")
    def transcribe(
        self,
        audio_path: Pathlike,
        language: str = 'auto',
        textnorm : str = 'woitn',  # ["withitn", "woitn"]
        timestamps : bool = False
    ):
        result = self.model.transcribe(audio_path, language=language, textnorm=textnorm,
                                     batch_size=8,
                                     timestamps=timestamps)
        return result[0].text
```

Sources: [ASR/OmniSenseVoice.py:5-18]()

## ASR Processing Workflow

The following sequence diagram illustrates how audio input is processed by the ASR component within the Linly-Talker system:

```mermaid
sequenceDiagram
    participant User
    participant WebUI as "Gradio WebUI"
    participant ASR as "ASR Component"
    participant LLM as "LLM Component"
    
    User->>WebUI: Provide voice input
    WebUI->>ASR: Forward audio data
    Note over ASR: Process using selected model (Whisper/FunASR/OmniSenseVoice)
    ASR->>WebUI: Return transcribed text
    WebUI->>LLM: Send transcribed text
    LLM->>WebUI: Return generated response
    WebUI->>User: Display transcription and response
```

Sources: [ASR/Whisper.py:115-118](), [ASR/FunASR.py:39-44](), [ASR/OmniSenseVoice.py:8-18]()

## Model Selection and Configuration

The Linly-Talker system allows selecting between the three ASR implementations based on different requirements:

| ASR Model | Strengths | Language Support | Dependencies |
|-----------|-----------|------------------|-------------|
| WhisperASR | Robust multilingual support, various model sizes | 98 languages | `openai-whisper` |
| FunASR | Optimized for Chinese, includes VAD and punctuation | Primarily Chinese | `funasr`, `modelscope` |
| OmniSenseVoice | Advanced features, auto language detection | Multiple languages | `OmniSenseVoice` |

Sources: [ASR/requirements_funasr.txt:1-3](), [ASR/requirements_OmniSenseVoice.txt:1](), [ASR/Whisper.py:1-5]()

## Installation and Setup

Each ASR implementation requires different dependencies:

### WhisperASR Setup
```bash
pip install -U openai-whisper
```

### FunASR Setup
```bash
pip install funasr
pip install modelscope
pip install -U rotary_embedding_torch  # Optional
```

### OmniSenseVoice Setup
```bash
pip install OmniSenseVoice
```

Or install via requirements files:
```bash
pip install -r ./ASR/requirements_funasr.txt
pip install -r ./ASR/requirements_OmniSenseVoice.txt
```

Sources: [ASR/Whisper.py:1-5](), [ASR/FunASR.py:1-10](), [ASR/requirements_funasr.txt:1-3](), [ASR/requirements_OmniSenseVoice.txt:1]()

## Implementation Notes

### Transcription Method
All ASR implementations follow a similar pattern with a `transcribe` method that takes an audio file path and returns the transcribed text:

```python
# Example usage pattern
asr_model = WhisperASR("./Whisper/tiny.pt")  # Or FunASR() or OmniSenseVoice(quantize=False)
transcribed_text = asr_model.transcribe("./audio.wav")
```

### Performance Measurement
Both WhisperASR and FunASR implementations use the `calculate_time` decorator to measure and log transcription performance, which can be useful for benchmarking and optimization.

Sources: [ASR/Whisper.py:115-118](), [ASR/FunASR.py:39-44](), [ASR/OmniSenseVoice.py:8-18]()

## Example Use Cases

1. **Voice Commands**: Process user voice commands to trigger actions in the Linly-Talker system
2. **Conversational Interaction**: Enable natural conversation with the digital human
3. **Transcription Services**: Use the ASR component independently for general speech-to-text tasks
4. **Multilingual Support**: Provide accessibility across different languages using WhisperASR's extensive language support

Sources: [ASR/Whisper.py:12-112]()

---

