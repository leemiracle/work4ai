<!-- source: DeepWiki mcp.deepwiki.com · repo AIGC-Audio/AudioGPT · page 5 Usage Guide · fetched 2026-11-19 -->

# Usage Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [NeuralSeq/inference/svs/ds_e2e.py](NeuralSeq/inference/svs/ds_e2e.py)
- [NeuralSeq/inference/svs/opencpop/map.py](NeuralSeq/inference/svs/opencpop/map.py)
- [README.md](README.md)
- [assets/7ef0ec0b.wav](assets/7ef0ec0b.wav)
- [assets/README.md](assets/README.md)
- [assets/detection.png](assets/detection.png)
- [assets/m2b.png](assets/m2b.png)
- [assets/mix1.wav](assets/mix1.wav)
- [assets/sound_extraction.png](assets/sound_extraction.png)
- [assets/tsd.png](assets/tsd.png)
- [audio-chatgpt.py](audio-chatgpt.py)
- [download.sh](download.sh)
- [requirements.txt](requirements.txt)

</details>



This guide provides comprehensive instructions for installing, setting up, and utilizing AudioGPT. It covers the basic usage patterns, available capabilities, and troubleshooting information to help you effectively interact with this multimodal AI system for audio processing tasks.

For installation instructions, please refer to the [Installation](#5.1) page which covers all requirements and setup procedures.

## System Overview

AudioGPT is a conversational AI system that provides access to various audio processing tools through a natural language interface. The system uses a Langchain agent to interpret user requests and route them to appropriate specialized tools for tasks like speech synthesis, audio generation, sound analysis, and visual-audio conversion.

### Architecture Diagram

```mermaid
graph TD
    User["User"] <--> UI["Gradio Interface"]
    UI --> Agent["Langchain Agent"]
    Agent --> ToolSelector["Tool Selection Logic"]
    
    subgraph "Audio Tools"
        ToolSelector --> SpeechTools["Speech Processing Tools"]
        ToolSelector --> AudioGenTools["Audio Generation Tools"]
        ToolSelector --> AnalysisTools["Audio Analysis Tools"]
        ToolSelector --> VisualTools["Visual-Audio Tools"]
    end
    
    SpeechTools --> TTS["Text-to-Speech (PortaSpeech)"]
    SpeechTools --> ASR["Speech Recognition (Whisper)"]
    SpeechTools --> StyleTTS["Style Transfer TTS (GenerSpeech)"]
    SpeechTools --> Binaural["Mono-to-Binaural (NeuralWarp)"]
    
    AudioGenTools --> T2A["Text-to-Audio (Make-An-Audio)"]
    AudioGenTools --> T2S["Text-to-Singing (DiffSinger/VISinger)"]
    AudioGenTools --> Inpaint["Audio Inpainting"]
    
    AnalysisTools --> A2T["Audio-to-Text"]
    AnalysisTools --> SoundDetect["Sound Detection"]
    AnalysisTools --> TargetDetect["Target Sound Detection (TSDNet)"]
    AnalysisTools --> Extract["Sound Extraction (LASSNet)"]
    
    VisualTools --> T2I["Text-to-Image (Stable Diffusion)"]
    VisualTools --> I2A["Image-to-Audio (Make-An-Audio)"]
    VisualTools --> Caption["Image Captioning (BLIP)"]
    VisualTools --> GeneFace["Audio to Talking Head (GeneFace)"]
    
    TTS --> OutputFiles["Output Files (.wav, .png, .mp4)"]
    ASR --> OutputFiles
    StyleTTS --> OutputFiles
    Binaural --> OutputFiles
    T2A --> OutputFiles
    T2S --> OutputFiles
    Inpaint --> OutputFiles
    A2T --> OutputFiles
    SoundDetect --> OutputFiles
    TargetDetect --> OutputFiles
    Extract --> OutputFiles
    T2I --> OutputFiles
    I2A --> OutputFiles
    Caption --> OutputFiles
    GeneFace --> OutputFiles
    
    OutputFiles --> UI
```

Sources: [audio-chatgpt.py:9-73](), [README.md:18-57]()

### User Interaction Flow

```mermaid
sequenceDiagram
    participant User
    participant UI as "Gradio Interface"
    participant Agent as "Langchain Agent"
    participant Tool as "Selected Audio Tool"
    
    User->>UI: Enter text query
    User->>UI: Upload file (if needed)
    UI->>Agent: Forward input
    Agent->>Agent: Analyze request
    Note over Agent: Uses OpenAI model to understand request
    Agent->>Tool: Select and invoke appropriate tool
    Tool->>Tool: Process request
    Note over Tool: Generates output files in audio/image/video directories
    Tool->>Agent: Return result/file path
    Agent->>UI: Format response with file references
    UI->>User: Display results and output files
```

Sources: [audio-chatgpt.py:36-73]()

## Basic Usage

### Launching AudioGPT

Start the system by running:

```bash
python audio-chatgpt.py
```

This launches a Gradio web interface, typically accessible at `http://127.0.0.1:7860/` in your web browser.

Sources: [audio-chatgpt.py:9-35]()

### Interface Components

The AudioGPT interface consists of:

1. **Chat area**: Where you type requests and view responses
2. **File upload buttons**: For audio and image inputs
3. **Output displays**: For viewing generated audio, images, and text

### General Interaction Pattern

1. Type your request in natural language, describing what you want to do
2. Upload files if your task requires input audio or images
3. Wait for processing - the system will select and run the appropriate tools
4. View the response and access any generated files

## Available Capabilities

AudioGPT provides access to numerous audio processing capabilities organized into four main categories:

### Speech Processing Tools

#### Text-to-Speech (TTS)
Converts text to natural-sounding speech.

**Example:** "Generate a speech with text 'hello world'"

Sources: [audio-chatgpt.py:275-296]()

#### Speech Recognition (ASR)
Transcribes speech from audio files.

**Example:** [Upload audio] "Transcribe this speech"

Sources: [audio-chatgpt.py:560-577]()

#### Style Transfer TTS
Generates speech in the style of a reference audio.

**Example:** [Upload reference audio] "Speak using the voice of this audio. The text is 'hello world'"

Sources: [audio-chatgpt.py:383-416]()

#### Mono-to-Binaural Conversion
Converts mono audio to binaural (3D) audio.

**Example:** [Upload mono audio] "Transfer the mono speech to a binaural one audio"

Sources: [audio-chatgpt.py:713-773]()

### Audio Generation Tools

#### Text-to-Audio (T2A)
Generates realistic audio from text descriptions.

**Example:** "Generate an audio of birds chirping"

Sources: [audio-chatgpt.py:140-212]()

#### Text-to-Singing (T2S)
Converts text and musical notations to singing voice.

**Example:** "Please generate a piece of singing voice. Text sequence is '小酒窝长睫毛AP是你最美的记号'. Note sequence is C#4/Db4 | F#4/Gb4 | G#4/Ab4 | A#4/Bb4 F#4/Gb4 | F#4/Gb4 C#4/Db4 | C#4/Db4 | rest | C#4/Db4 | A#4/Bb4 | G#4/Ab4 | A#4/Bb4 | G#4/Ab4 | F4 | C#4/Db4. Note duration sequence is 0.407140 | 0.376190 | 0.242180 | 0.509550 0.183420 | 0.315400 0.235020 | 0.361660 | 0.223070 | 0.377270 | 0.340550 | 0.299620 | 0.344510 | 0.283770 | 0.323390 | 0.360340."

Sources: [audio-chatgpt.py:298-339](), [audio-chatgpt.py:341-381](), [NeuralSeq/inference/svs/ds_e2e.py:13-47]()

#### Audio Inpainting
Fills in missing or corrupted parts of audio.

**Example:** [Upload audio] "I want to inpaint this audio"

Sources: [audio-chatgpt.py:418-558]()

### Audio Analysis Tools

#### Audio-to-Text (A2T)
Generates textual descriptions of audio content.

**Example:** [Upload audio] "Please tell me the text description of this audio"

Sources: [audio-chatgpt.py:578-587]()

#### Sound Detection
Identifies various sounds in audio.

**Example:** [Upload audio] "What events does this audio include?"

Sources: [audio-chatgpt.py:612-673]()

#### Target Sound Detection
Detects specific sounds described by the user.

**Example:** [Upload audio] "Please help me detect the target sound in the audio based on description: 'I want to detect Applause event'"

Sources: [audio-chatgpt.py:775-816]()

#### Sound Extraction
Extracts specific sounds from audio.

**Example:** [Upload audio] "Please help me extract the sound events from the audio based on the description: 'a person shouts nearby and then emergency vehicle sirens sounds'"

Sources: [audio-chatgpt.py:675-712]()

### Visual-Audio Conversion Tools

#### Text-to-Image (T2I)
Generates images from text descriptions.

**Example:** "Generate an image of a sunset over the ocean"

Sources: [audio-chatgpt.py:104-124]()

#### Image-to-Audio (I2A)
Creates audio that represents an image.

**Example:** [Upload image] "Generate the audio of this image"

Sources: [audio-chatgpt.py:214-273]()

#### Image Captioning
Describes the content of images.

**Example:** [Upload image] "Describe this image"

Sources: [audio-chatgpt.py:126-138]()

#### Audio to Talking Head (GeneFace)
Generates a talking face video synchronized with audio.

**Example:** [Upload audio] "Generate a talking face video for this audio"

Sources: [audio-chatgpt.py:589-610]()

## Detailed Usage Examples

### Example 1: Text-to-Speech Generation

```mermaid
sequenceDiagram
    participant User
    participant System as "AudioGPT"
    participant TTS as "TTS Tool (PortaSpeech)"
    
    User->>System: "Generate a speech with text 'hello world'"
    System->>TTS: Select TTS tool and pass text
    TTS->>TTS: Process text through PortaSpeech model
    TTS->>TTS: Generate audio file with UUID name
    TTS->>System: Return audio file path (e.g. audio/fd5cf55e.wav)
    System->>User: "I've generated speech saying 'hello world'. Here's the audio: [audio playback widget]"
```

1. Type: "Generate a speech with text 'hello world'"
2. AudioGPT selects the TTS tool (PortaSpeech model)
3. The system generates a .wav file with a unique ID
4. You can play the audio directly in the interface or access it in the `audio/` directory

Sources: [audio-chatgpt.py:275-296](), [assets/README.md:1-9]()

### Example 2: Sound Detection

```mermaid
sequenceDiagram
    participant User
    participant System as "AudioGPT"
    participant SoundDetect as "Sound Detection Tool"
    
    User->>System: Upload audio file
    User->>System: "What events does this audio include?"
    System->>SoundDetect: Pass audio for analysis
    SoundDetect->>SoundDetect: Extract features and detect sounds
    SoundDetect->>SoundDetect: Generate spectrogram visualization
    SoundDetect->>System: Return visualization image with detected events
    System->>User: "I detected the following sounds: [list]. Here's a visualization: [image]"
```

1. Upload an audio file using the upload button
2. Type: "What events does this audio include?"
3. AudioGPT analyzes the audio using the Sound Detection tool
4. The system provides a visualization showing detected sounds over time

Sources: [audio-chatgpt.py:612-673](), [assets/README.md:69-76]()

### Example 3: Audio Inpainting

```mermaid
sequenceDiagram
    participant User
    participant System as "AudioGPT"
    participant Inpaint as "Audio Inpainting Tool"
    
    User->>System: Upload audio file
    User->>System: "I want to inpaint this audio"
    System->>Inpaint: Process audio for visualization
    Inpaint->>System: Return mel-spectrogram visualization
    System->>User: "Here's the audio visualization. Press 'Predict Masked Place' to continue"
    User->>System: Press "Predict Masked Place" button
    System->>Inpaint: Process inpainting request with mask
    Inpaint->>System: Return inpainted audio and visualization
    System->>User: "I've inpainted the audio. Here's the result: [audio file]"
```

1. Upload an audio file
2. Type: "I want to inpaint this audio"
3. AudioGPT visualizes the audio as a mel-spectrogram
4. Press the "Predict Masked Place" button
5. The system generates an inpainted version of the audio

Sources: [audio-chatgpt.py:418-558](), [assets/README.md:40-52]()

## Understanding Output Files

AudioGPT generates various types of output files that are stored in specific directories:

| File Type | Directory | Format | Description |
|-----------|-----------|--------|-------------|
| Audio     | `audio/`  | .wav   | Generated or processed audio files |
| Images    | `image/`  | .png   | Visualizations or generated images |
| Videos    | `video/`  | .mp4   | Talking head animations from GeneFace |

File names are typically randomized UUIDs to ensure uniqueness, such as `audio/fd5cf55e.wav`. The system will reference these files in its responses, allowing you to access and download them.

Sources: [audio-chatgpt.py:77-102](), [audio-chatgpt.py:208-212](), [audio-chatgpt.py:270-273]()

## Troubleshooting

### Common Issues and Solutions

| Issue | Possible Cause | Solution |
|-------|----------------|----------|
| Model loading errors | Missing checkpoints | Run `download.sh` again to download missing model files |
| CUDA errors | GPU compatibility issues | Check CUDA installation with `nvidia-smi`; some models can run on CPU by setting `device='cpu'` |
| Slow processing | Large models loading | Initial loading of models takes time; subsequent runs are faster |
| File upload issues | Incompatible format | Use .wav for audio files, .png/.jpg for images |
| "No module named..." errors | Missing dependencies | Run `pip install -r requirements.txt` again |

### General Troubleshooting Steps

1. **Check model downloads**: Ensure all checkpoints were downloaded correctly
2. **Verify GPU availability**: Run `nvidia-smi` to check GPU status
3. **Check available disk space**: Generated files require adequate storage
4. **Restart the application**: Sometimes simply restarting can resolve issues
5. **Check console output**: Look for error messages in the terminal running AudioGPT

Sources: [README.md:12-14](), [download.sh:1-43](), [requirements.txt:1-71]()

## Model Capabilities and Limitations

AudioGPT combines multiple foundation models, each with its own capabilities and limitations:

- **Text-to-Speech**: PortaSpeech model supports English text primarily
- **Text-to-Audio**: Make-An-Audio requires detailed text descriptions for best results
- **Speech Recognition**: Whisper supports multiple languages but works best with clear audio
- **Text-to-Singing**: DiffSinger works with specific notation format (text, notes, durations)
- **Style Transfer TTS**: GenerSpeech requires good quality reference audio

Be aware that some tasks (like GeneFace talking head generation or audio inpainting) require significant computational resources and may run slowly on systems without powerful GPUs.

Sources: [audio-chatgpt.py:140-816](), [README.md:18-57]()

---

