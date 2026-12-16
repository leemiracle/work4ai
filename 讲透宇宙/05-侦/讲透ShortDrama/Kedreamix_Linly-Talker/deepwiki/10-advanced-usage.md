<!-- source: DeepWiki mcp.deepwiki.com · repo Kedreamix/Linly-Talker · page 10 Advanced Usage · fetched 2026-11-12 -->

# Advanced Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- TFG/MuseTalk.py
- TFG/MuseV.py
- app.py
- app_img.py
- app_multi.py
- app_vits.py
- inputs/boy.png
- inputs/girl.png
- requirements_webui.txt
- webui.py

</details>



This document covers advanced usage scenarios and techniques for the Linly-Talker system. It's intended for users who are already familiar with the basic functionality and want to explore more sophisticated features, customization options, and integration methods. For installation instructions, see [Installation and Setup](#9), and for basic usage, refer to the [WebUI and User Interface](#3) documentation.

## Multi-turn Dialogue

Multi-turn dialogue allows for more natural and context-aware conversations with digital humans by maintaining conversation history and context between interactions. This section explains how to configure and use multi-turn conversations effectively.

### Configuration and Usage

The multi-turn dialogue mode is implemented primarily through the `app_multi.py` script, which creates a specialized interface that tracks conversation history. Key components include:

```mermaid
flowchart TD
    User(["User"]) <--> WebUI["Gradio WebUI"]
    WebUI --> History["Conversation History"]
    WebUI --> System["System Configuration"]
    
    History --> LLM["LLM Component"]
    System --> LLM
    
    LLM --> ResponseGen["Response Generation"]
    ResponseGen --> TTS["Text-to-Speech"]
    TTS --> TFG["Talking Face Generation"]
    
    TFG --> WebUI
    
    subgraph "Multi-turn Components"
        History
        System
        clear["History Clearing"]
        modify["System Modification"]
    end
    
    WebUI --> clear
    WebUI --> modify
    
    clear --> History
    modify --> System
```

To use multi-turn dialogue:

1. **System Configuration**: Use the "System (设定角色)" text box to define the character's behavior and personality.
   
   ```
   Default system: '你是一个很有帮助的助手' (You are a helpful assistant)
   ```

2. **Conversation Flow**: Input your messages in the prompt box or via voice input. The system maintains the conversation history in the chatbot component.

3. **Session Management**: Use the dedicated buttons to:
   - Clear conversation history (🧹 清除历史对话)
   - Modify system prompt and restart the conversation (🛠️ 设置system并清除历史对话)

4. **Digital Human Response**: After chatting, use the "🎬 生成数字人视频" button to generate a video of the digital human responding to the latest message.

### Advanced Configuration Options

The multi-turn mode offers several advanced parameters that can be adjusted through the web interface:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| Voice | Voice selection for the digital human | zh-CN-XiaoxiaoNeural |
| Rate | Speech rate adjustment | 0 |
| Volume | Voice volume | 100 |
| Pitch | Voice pitch adjustment | 0 |
| Batch size | Batch processing size for face generation | 1 |

Sources: [app_multi.py:107-157](), [webui.py:485-572]()

## Customizing Digital Humans

Linly-Talker provides extensive customization options for digital humans, allowing you to adjust appearance, voice, and behavior to create personalized interactive characters.

### Character Appearance Customization

You can customize the digital human's appearance through:

1. **Pre-defined Characters**: Choose between default male and female characters.
2. **Custom Characters**: Upload your own images to create a custom digital human.
3. **Animation Style**: Configure parameters such as pose style, expression scale, and blink rate.

```mermaid
flowchart TD
    ImageSource["Image Source Selection"] --> |"Upload custom"| CustomImage["Custom Image"]
    ImageSource --> |"Select predefined"| PresetCharacters["Preset Characters"]
    PresetCharacters --> |"女性角色"| FemaleChar["Female Character"]
    PresetCharacters --> |"男性角色"| MaleChar["Male Character"]
    
    CustomImage --> Preprocessing["Image Preprocessing"]
    FemaleChar --> Preprocessing
    MaleChar --> Preprocessing
    
    Preprocessing --> |"crop/resize/full/extcrop/extfull"| ProcessedImage["Processed Image"]
    ProcessedImage --> TalkerModel["Talking Face Model"]
    
    subgraph "Animation Parameters"
        PoseStyle["Pose Style (0-45)"]
        ExpWeight["Expression Scale (0-3)"]
        BlinkEyes["Eye Blinking"]
        Resolution["Face Resolution (256/512)"]
        StillMode["Still Mode Toggle"]
        FPS["FPS Setting"]
        Enhancer["GFPGAN Enhancer"]
    end
    
    PoseStyle --> TalkerModel
    ExpWeight --> TalkerModel
    BlinkEyes --> TalkerModel
    Resolution --> TalkerModel
    StillMode --> TalkerModel
    FPS --> TalkerModel
    Enhancer --> TalkerModel
    
    TalkerModel --> FinalVideo["Final Digital Human Video"]
```

The system supports the following preprocessing types:
- `crop`: Crops the face from the image
- `resize`: Resizes the image while maintaining proportions
- `full`: Uses the full image
- `extcrop`: Extended crop with more context
- `extfull`: Extended full image processing

### Voice Customization

The system supports multiple text-to-speech (TTS) methods and voice cloning techniques:

1. **Edge-TTS**: Microsoft Edge's TTS system with multiple language options
2. **PaddleTTS**: Baidu's PaddlePaddle-based TTS system
3. **GPT-SoVITS**: Voice cloning with reference audio
4. **CosyVoice**: Advanced voice cloning with three modes:
   - Pretrained voice models
   - 3-second reference-based voice cloning
   - Cross-lingual voice cloning

For voice cloning, you can:
- Upload reference audio
- Record your own voice as reference
- Provide text matching the reference audio
- Configure language settings for input and output

### Model Selection and Configuration

You can select from various models for each system component:

1. **LLM Models**: Qwen, Qwen2, Linly, Gemini, ChatGLM, ChatGPT, GPT4Free, QAnything
2. **ASR Models**: Whisper (tiny/base), FunASR, OmniSenseVoice
3. **TTS Models**: Edge-TTS, PaddleTTS, GPT-SoVITS, CosyVoice
4. **Talking Face Models**: SadTalker, Wav2Lip/Wav2Lipv2, NeRFTalk, MuseTalk

Sources: [webui.py:390-463](), [app_img.py:93-248](), [app_vits.py:91-198]()

## Face Detection and Processing

The face detection and processing pipeline is a critical component for generating realistic talking faces. This section details the advanced settings and processing steps.

### Face Detection Pipeline

```mermaid
flowchart TD
    InputImage["Input Image"] --> FaceDetection["Face Detection"]
    FaceDetection --> FaceAlignment["Face Alignment"]
    FaceAlignment --> |"Preprocess options"| ImagePreprocessing["Image Preprocessing"]
    
    ImagePreprocessing --> |"crop"| CroppedFace["Cropped Face"]
    ImagePreprocessing --> |"resize"| ResizedImage["Resized Image"]
    ImagePreprocessing --> |"full"| FullImage["Full Image"]
    ImagePreprocessing --> |"extcrop"| ExtendedCrop["Extended Crop"]
    ImagePreprocessing --> |"extfull"| ExtendedFull["Extended Full"]
    
    CroppedFace --> ModelInput["Model Input"]
    ResizedImage --> ModelInput
    FullImage --> ModelInput
    ExtendedCrop --> ModelInput
    ExtendedFull --> ModelInput
    
    ModelInput --> TFGModel["TFG Model (SadTalker/Wav2Lip/etc.)"]
    
    subgraph "Optional Enhancement"
        Enhancer["GFPGAN Enhancer"]
    end
    
    TFGModel --> |"Optional"| Enhancer
    TFGModel --> |"Direct output"| FinalOutput["Final Output"]
    Enhancer --> FinalOutput
```

### Advanced Face Rendering Options

#### SadTalker Options

SadTalker provides the most comprehensive set of options for face animation:

| Parameter | Description | Range/Options | Default |
|-----------|-------------|--------------|---------|
| Pose style | Controls head pose movement | 0-45 | 0 |
| Expression scale | Controls facial expression intensity | 0-3 | 1 |
| Face model resolution | Model resolution for face generation | 256/512 | 256 |
| Still mode | Reduces head motion (works with 'full' preprocess) | True/False | False |
| FPS | Frames per second in generation | 1-30 | 20 |
| GFPGAN enhancer | Face enhancement (slower processing) | True/False | False |
| Blink every | Whether to add eye blinking | True/False | True |

#### MuseTalk Settings

MuseTalk requires additional preparation steps:

1. **Model Initialization**: Load the MuseTalk model before processing
2. **Reference Video**: Upload a reference video for animation
3. **BBox Shift**: Adjust the bounding box to control mouth movements
   - Positive values increase mouth opening
   - Negative values decrease mouth opening

### Implementation Details

The face processing pipeline involves several key steps:

1. **Face Detection**: Identifies and locates faces in the input image
2. **Preprocessing**: Prepares the face image according to the selected method
3. **Animation**: Generates facial movements based on audio
4. **Post-processing**: Optional enhancement using GFPGAN

Sources: [webui.py:215-256](), [TFG/MuseTalk.py:121-527]()

## Multi-modal Integration

Linly-Talker supports advanced integration between different modalities (text, audio, and video) to create a cohesive digital human experience.

### Real-time Audio-Visual Synchronization

The system carefully synchronizes speech audio with facial movements to create realistic talking animations:

1. **Audio Analysis**: Extracts features from generated speech audio
2. **Motion Mapping**: Maps audio features to facial movements
3. **Rendering**: Generates synchronized video frames

```mermaid
sequenceDiagram
    participant User
    participant LLM as "LLM Processing"
    participant TTS as "TTS Synthesis"
    participant TFG as "Talking Face Generation"
    
    User->>LLM: Input text/voice
    LLM->>TTS: Generated response
    TTS->>TFG: Audio file
    
    Note over TFG: Audio feature extraction
    Note over TFG: Face animation generation
    Note over TFG: Lip synchronization
    
    TFG->>User: Synchronized talking face video
```

### Cross-model Integration

The system enables integration between different models, allowing for:

1. **Voice Cloning + Talking Face**: Use your voice as input, clone it, and apply it to a digital human
2. **LLM + Voice Cloning**: Generate responses with advanced LLMs and deliver them in a cloned voice
3. **Custom Image + Custom Voice**: Create fully personalized digital humans

Sources: [webui.py:260-339](), [app_vits.py:62-127]()

## Command-line and API Integration

For advanced users and developers, Linly-Talker provides both command-line configuration and API access.

### Configuration Options

The system can be configured through:

1. **Command-line Arguments**: Set up server parameters, model selections, and paths
2. **Configuration Files**: Use `configs.py` to set persistent configuration

Key configuration options include:

- Server settings (IP, port, SSL certificates)
- Model paths and preferences
- Default parameter values

### API Integration

The system provides API endpoints for programmatic access:

1. **LLM API**: Generate text responses
2. **TTS API**: Convert text to speech
3. **Talker API**: Generate talking face videos

This allows integration with external applications and services.

For detailed API documentation, see [API Reference](#8).

Sources: [webui.py:12-47](), [app.py:181-199]()

## Troubleshooting and Performance Optimization

### Memory Management

The system includes utilities for managing memory usage, especially important when running memory-intensive models:

```python
# Memory management function
def clear_memory():
    gc.collect()
    torch.cuda.empty_cache()
    torch.cuda.ipc_collect()
```

For better performance:

1. Use smaller model variants when full capacity isn't needed
2. Set appropriate batch sizes for your hardware
3. Consider lower resolution face models (256 instead of 512)
4. Avoid enabling the GFPGAN enhancer on less powerful hardware

### Common Issues and Solutions

| Issue | Possible Cause | Solution |
|-------|---------------|----------|
| Out of memory errors | Too large models/resolution | Reduce batch size, use smaller models |
| Slow face generation | Face enhancer enabled | Disable GFPGAN enhancer |
| Microphone not working | Browser permissions | Grant microphone access, use SSL |
| Poor lip sync | Incorrect preprocessing | Try different preprocessing methods |
| ASR failures | Network issues | Use offline ASR models |

Sources: [webui.py:63-77](), [requirements_webui.txt:1-113]()

---

This advanced usage guide covers the key aspects of extending and customizing the Linly-Talker system. For specific component details, refer to their dedicated wiki pages.

---

