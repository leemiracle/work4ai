<!-- source: DeepWiki mcp.deepwiki.com · repo jianchang512/clone-voice · page 3 Usage Guide · fetched 2026-11-12 -->

# Usage Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- LICENSE
- README.md
- README_EN.md
- templates/index.html

</details>



This document provides comprehensive instructions for using the Clone Voice system. It covers both text-to-speech conversion and voice cloning functionality through the web interface. For installation instructions, please refer to [Installation & Setup](#1.1).

## System Overview

The Clone Voice tool provides a web-based interface for interacting with the XTTS v2 model. The system offers two primary functions:

1. **Text-to-Speech (TTS)**: Convert written text to spoken audio using a selected voice
2. **Speech-to-Speech (STS)**: Clone a voice by transforming one audio file to use the characteristics of another voice

### User Workflow Diagram

```mermaid
flowchart TD
    Start["Web Interface (http://127.0.0.1:9988)"]
    ChooseMode["Select Mode via Toggle Buttons"]
    
    subgraph "Text-to-Speech Process"
        TTS_Model["Select TTS Model"]
        TTS_Voice["Select/Record Voice Sample"]
        TTS_Lang["Choose Language"]
        TTS_Speed["Set Speed (0.1-2.0)"]
        TTS_Input["Input Text/Import SRT"]
        TTS_Generate["Click 'Start generating'"]
    end
    
    subgraph "Speech-to-Speech Process"
        STS_Voice["Select Target Voice"]
        STS_Upload["Upload Source Audio"]
        STS_Generate["Click 'Start generating'"]
    end
    
    Result["Play/Download Generated Audio"]
    
    Start --> ChooseMode
    ChooseMode -->|"Text->Speech"| TTS_Model
    ChooseMode -->|"Speech->Speech"| STS_Voice
    
    TTS_Model --> TTS_Voice
    TTS_Voice --> TTS_Lang
    TTS_Lang --> TTS_Speed
    TTS_Speed --> TTS_Input
    TTS_Input --> TTS_Generate
    
    STS_Voice --> STS_Upload
    STS_Upload --> STS_Generate
    
    TTS_Generate --> Result
    STS_Generate --> Result
```

Sources: README.md, templates/index.html

## Text-to-Speech Usage

The Text-to-Speech functionality allows you to generate spoken audio from written text using a selected voice model.

### Step-by-step Instructions

1. In the web interface, click the **"Text ->Speech"** button at the top
2. Select a model from the "Model:" dropdown
   - Choose "Default" for the standard model
   - Custom models will be listed if available (must be enabled first)
3. Select a voice sample using one of these methods:
   - Choose from existing voices in the dropdown
   - Upload a voice sample by clicking "From Local Upload"
   - Record your own voice using the recording controls
4. Choose the language of your input text from the dropdown
5. Set the speech speed (between 0.1-2.0, with 1.0 being normal speed)
6. Enter the text you want to convert in the text box or import an SRT subtitle file
7. Click "Start generating immediately" to begin conversion
8. Once processing completes, the generated audio will appear at the bottom for playback

### Voice Recording

To record a voice sample directly in the browser:

1. Click the "Start recording" button to begin capturing audio
2. Speak clearly for 5-20 seconds (recording automatically stops after 20 seconds)
3. Click "Stop recording" when finished
4. Review your recording by playing it back
5. Click "Use this recording" to add it to your voice options

For optimal results:
- Record in a quiet environment with minimal background noise
- Speak clearly and at a consistent volume
- Aim for 5-20 seconds of continuous speech
- Use high-quality microphone if available

```mermaid
sequenceDiagram
    participant User
    participant UI as "Web Interface"
    participant API as "Flask API"
    participant Processor as "TTS Processor"
    participant Model as "XTTS Model"
    
    User->>UI: Select TTS mode
    User->>UI: Input text
    User->>UI: Select voice/language/speed
    User->>UI: Click "Start generating"
    
    UI->>API: POST to /tts endpoint
    API->>Processor: Process TTS request
    Processor->>Model: Generate speech with parameters
    Model->>API: Return processed audio
    API->>UI: Return audio file path
    UI->>User: Display audio player
```

Sources: README.md, templates/index.html(lines 154-258, 293-299)

## Voice-to-Voice Conversion (Voice Cloning)

The Speech-to-Speech functionality allows you to transform a source audio file to use the characteristics of a target voice.

### Step-by-step Instructions

1. In the web interface, click the **"Speech ->Speech"** button at the top
2. Select the target voice you want to clone from the dropdown menu
3. Upload a source audio file using one of these methods:
   - Drag and drop an audio file onto the upload area
   - Click on the upload area to browse and select a file
4. Click "Start generating immediately" to begin the voice conversion
5. Once processing completes, the generated audio will appear at the bottom for playback

### Source Audio Requirements

For best cloning results:
- Use clear audio with minimal background noise or music
- Use WAV, MP3, or FLAC format audio files
- Optimal duration for source material is 30-120 seconds
- Ensure the audio contains clear, distinct vocal characteristics

```mermaid
sequenceDiagram
    participant User
    participant UI as "Web Interface"
    participant Upload as "Upload Endpoint"
    participant API as "Flask API"
    participant Processor as "STS Processor"
    participant Model as "XTTS Model"
    
    User->>UI: Select STS mode
    User->>UI: Upload source audio
    UI->>Upload: POST to /upload endpoint
    Upload->>UI: Confirm upload success
    
    User->>UI: Select target voice
    User->>UI: Click "Start generating"
    
    UI->>API: POST to /sts endpoint
    API->>Processor: Process STS request
    Processor->>Model: Convert voice
    Model->>API: Return processed audio
    API->>UI: Return audio file path
    UI->>User: Display audio player
```

Sources: README.md, templates/index.html(lines 156-157, 259-285, 293-299)

## Model Management

The Clone Voice system supports both the default model and custom models. Models can be enabled or disabled as needed through the interface.

### Model Controls

Models are managed through the buttons at the top of the interface:

1. **Default model**: Always available and enabled
2. **Custom models**: Can be toggled on/off by clicking the corresponding model button

Each model button displays the current status:
- "Running" indicates the model is enabled and ready for use
- "Stopped" indicates the model is disabled

### Using Custom Models

To use a specific model for text-to-speech:

1. Ensure the model is enabled (shows "Running" status)
2. Select the model from the "Model:" dropdown
3. When using a custom model, the voice selection dropdown will be disabled as the model uses its built-in voice characteristics
4. Proceed with the text-to-speech process as normal

Sources: templates/index.html(lines 160-163, 169-172, 376-391)

## Language Support

The system supports 16 languages for text-to-speech conversion:

| Language | Code |
|----------|------|
| Chinese | zh-cn |
| English | en |
| Japanese | ja |
| Korean | ko |
| Spanish | es |
| German | de |
| French | fr |
| Italian | it |
| Turkish | tr |
| Russian | ru |
| Portuguese | pt |
| Polish | pl |
| Dutch | nl |
| Arabic | ar |
| Hungarian | hu |
| Czech | cs |

To select a language, use the "Language:" dropdown in the Text-to-Speech mode interface.

Sources: README.md(lines 12), templates/index.html(lines 174-193)

## System Architecture

The following diagram illustrates how requests flow through the system when using the web interface:

```mermaid
flowchart TD
    WebUI["Web Interface
    (templates/index.html)"]
    FlaskApp["Flask Application
    (app.py)"]
    
    TTS_API["TTS API Endpoint
    (/tts)"]
    STS_API["STS API Endpoint
    (/sts)"]
    
    Upload["Upload Endpoint
    (/upload)"]
    
    XTTSv2["XTTS v2 Model"]
    TTS_Processor["TTS Processor"]
    STS_Processor["STS Processor"]
    
    FileStorage["File Storage
    (/static/ttslist/)"]
    
    WebUI -->|"POST request"| TTS_API
    WebUI -->|"POST request"| STS_API
    WebUI -->|"POST file"| Upload
    
    TTS_API --> TTS_Processor
    STS_API --> STS_Processor
    
    TTS_Processor --> XTTSv2
    STS_Processor --> XTTSv2
    
    XTTSv2 --> FileStorage
    FileStorage -->|"File path"| FlaskApp
    FlaskApp -->|"JSON response"| WebUI
```

Sources: README.md, templates/index.html

## Performance Considerations

### CUDA Acceleration

If your system has an NVIDIA GPU with proper CUDA configuration, the application will automatically use GPU acceleration for faster processing. This significantly improves processing speed, especially for longer texts or complex voice transformations.

To verify CUDA is properly configured:
1. Run `nvcc --version` in a command prompt to check CUDA version
2. Run `nvidia-smi` to verify your GPU is properly detected

### Processing Time Factors

Several factors affect processing time:
- Text length (for TTS) or audio length (for STS)
- Voice complexity and quality
- Hardware capabilities (GPU vs CPU)
- Selected model
- Network speed (for first-time model loading)

During processing, a timer displays the elapsed time to indicate progress.

Sources: README.md(lines 57, 149-162), README_EN.md(lines 56, 100-112)

## Troubleshooting

Common issues and solutions:

| Issue | Solution |
|-------|----------|
| Model not loading | Ensure model files are correctly placed in the `tts` directory with all three folders present |
| "Text length exceeds character limit" error | Break longer sentences into shorter ones separated by periods, or modify the limits in `clone/character.json` |
| Speech-to-Speech not working | Check if STS is enabled in the `.env` file with `ENABLE_STS=1` |
| Slow processing | Verify CUDA is properly configured for GPU acceleration |
| Poor voice quality | Use clearer voice samples with minimal background noise |
| Symbol not found error (__svml_cosf8_ha) | Download the required DLL file as described in the README |

For more detailed configuration options, see [Configuration](#4).

Sources: README.md(lines 110-146), README_EN.md(lines 116-139)

## File Organization

Generated files and user uploads are organized in the following directories:

- **Voice samples**: Stored in `/static/voicelist/`
- **Generated TTS outputs**: Stored in `/static/ttslist/`
- **Temporary files**: Stored in `/static/tmp/`
- **Model files**: Stored in the `tts` directory

Sources: templates/index.html(lines 414, 636, 722)

---

