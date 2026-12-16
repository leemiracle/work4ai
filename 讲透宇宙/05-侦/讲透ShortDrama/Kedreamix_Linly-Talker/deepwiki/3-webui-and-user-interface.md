<!-- source: DeepWiki mcp.deepwiki.com · repo Kedreamix/Linly-Talker · page 3 WebUI and User Interface · fetched 2026-11-12 -->

# WebUI and User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- LLM/README.md
- TFG/MuseTalk.py
- TFG/MuseV.py
- TTS/README.md
- app.py
- app_img.py
- app_multi.py
- app_vits.py
- docs/UI4.png
- docs/UI5.png
- docs/WebUI.png
- docs/WebUI2.png
- docs/WebUI3.png
- inputs/boy.png
- inputs/girl.png
- requirements_webui.txt
- webui.py

</details>



This document details the web-based user interface implementation of the Linly-Talker system, which provides interactive access to the digital human dialogue capabilities. The focus is on how users can interact with the system through the Gradio-based UI and the different application variants available. For information about the underlying components such as LLM, ASR, TTS, or TFG, please refer to their respective documentation pages.

## Overview

The Linly-Talker WebUI is implemented using Gradio, a Python library for creating customizable web interfaces for machine learning models. The interface allows users to interact with the digital human system through text or voice inputs and receive responses in the form of synthesized speech and animated talking faces.

```mermaid
graph TD
    subgraph "User Interface Components"
        UI[WebUI] --> InputOptions["Input Options"]
        UI --> ModelSelections["Model Selections"]
        UI --> OutputDisplays["Output Displays"]
        UI --> ParameterControls["Parameter Controls"]
        
        InputOptions --> TextInput["Text Input"]
        InputOptions --> VoiceInput["Voice Input"]
        
        ModelSelections --> LLMSelect["LLM Selection"]
        ModelSelections --> ASRSelect["ASR Selection"]
        ModelSelections --> TTSSelect["TTS Selection"]
        ModelSelections --> TFGSelect["TFG Selection"]
        
        OutputDisplays --> VideoOutput["Video Output"]
        OutputDisplays --> AudioOutput["Audio Output"]
        OutputDisplays --> TextOutput["Text Output"]
        
        ParameterControls --> VoiceParams["Voice Parameters"]
        ParameterControls --> TalkerParams["Talker Parameters"]
    end
```

Sources: [webui.py:398-462](), [app.py:108-157]()

## WebUI Architecture

The WebUI system is structured around different application variants that share common components but provide different user experiences. All variants leverage the same underlying Linly-Talker engine while offering specialized interfaces.

```mermaid
graph TD
    subgraph "WebUI Implementation"
        CoreFunctions["Core Functions"] --> AppVariants["Application Variants"]
        CoreFunctions --> CommonComponents["Common Components"]
        
        AppVariants --> BasicApp["Basic App (app.py)"]
        AppVariants --> ImageApp["Image App (app_img.py)"]
        AppVariants --> MultiTurnApp["Multi-turn App (app_multi.py)"]
        AppVariants --> VITSApp["Voice Clone App (app_vits.py)"]
        
        CommonComponents --> ASRModule["ASR Module"]
        CommonComponents --> LLMModule["LLM Module"]
        CommonComponents --> TTSModule["TTS Module"]
        CommonComponents --> TFGModule["TFG Module"]
        
        CoreFunctions --> Asr["Asr()"]
        CoreFunctions --> TTS_response["TTS_response()"]
        CoreFunctions --> LLM_response["LLM_response()"]
        CoreFunctions --> Talker_response["Talker_response()"]
    end
```

Sources: [webui.py:53-62](), [webui.py:93-173](), [webui.py:182-256]()

### Core Components

The WebUI is composed of several key functional components that handle different aspects of the user interaction:

| Component | Function | Implementation |
|-----------|----------|----------------|
| Input Handling | Processes text or voice inputs from the user | TextBox and Audio components |
| ASR Integration | Converts speech to text | `Asr()` function |
| LLM Integration | Generates responses to user queries | `LLM_response()` function |
| TTS Integration | Converts text responses to speech | `TTS_response()` function |
| TFG Integration | Generates talking face animations | `Talker_response_img()`, `human_response()` functions |
| Output Display | Shows video output of the talking digital human | Video component |

Sources: [webui.py:52-173](), [webui.py:215-338]()

### Data Flow

The following diagram illustrates the typical data flow when a user interacts with the Linly-Talker WebUI:

```mermaid
sequenceDiagram
    participant User
    participant WebUI as "Gradio WebUI"
    participant ASR as "Asr() Function"
    participant LLM as "LLM_response() Function"
    participant TTS as "TTS_response() Function"
    participant TFG as "Talker_response_img() Function"
    
    User->>WebUI: Input (Text/Voice)
    alt Voice Input
        WebUI->>ASR: Process Audio Input
        ASR->>WebUI: Return Transcribed Text
    end
    WebUI->>LLM: Send Question
    LLM->>TTS: Generate Speech from Response
    TTS->>WebUI: Return Audio
    WebUI->>TFG: Generate Talking Face
    TFG->>WebUI: Return Video
    WebUI->>User: Display Final Video
```

Sources: [webui.py:53-62](), [webui.py:182-214](), [webui.py:215-256]()

## Application Variants

The Linly-Talker system provides several application variants, each designed for different use cases.

### Basic App

The basic application provides a simple interface for text or voice input and digital human video output. It is implemented in `app.py` and offers core functionality without advanced features.

Key features:
- Text and voice input
- Digital human video response
- Voice parameter adjustment

Sources: [app.py:108-177]()

### Image App

The Image App variant, implemented in `app_img.py`, allows users to upload custom images to personalize the digital human avatar. It adds image upload and preprocessing options.

Key features:
- Custom image upload for avatar
- SadTalker parameter configuration
- Preprocessing options for images

Sources: [app_img.py:94-259](), [webui.py:574-659]()

### Multi-turn App

The Multi-turn App, implemented in `app_multi.py`, provides a chat-like interface for holding ongoing conversations with the digital human.

Key features:
- Conversation history
- System prompt configuration
- Contextual responses

Sources: [app_multi.py:157-242](), [webui.py:485-572]()

### Voice Clone App

The Voice Clone App, implemented in `app_vits.py`, adds voice cloning capabilities using GPT-SoVITS technology.

Key features:
- Voice cloning from reference audio
- Custom voice parameter adjustment
- Integration with GPT-SoVITS

Sources: [app_vits.py:129-198]()

### MuseTalk Integration

MuseTalk provides an alternative talking face generation approach, allowing users to use video references for more realistic facial animations.

Key features:
- Video reference upload
- Real-time frame processing
- Advanced blending techniques

Sources: [TFG/MuseTalk.py:121-527](), [webui.py:677-759]()

## User Interface Components

The WebUI is built using Gradio components that enable different forms of interaction. Here's a breakdown of the main interface elements:

### Input Options

1. **Text Input**: A text box for typing questions or commands
   ```python
   msg = gr.Textbox(label="输入文字/问题", lines=3, placeholder='请输入文本或问题...')
   ```

2. **Voice Input**: An audio component that accepts microphone or uploaded audio
   ```python
   question_audio = gr.Audio(sources=['microphone','upload'], type="filepath", label='语音对话')
   ```

Sources: [webui.py:536-542](), [webui.py:593-595]()

### Model Selection

The interface allows users to select different models for each component of the system:

1. **LLM Selection**: Choose the language model (Qwen, Linly, Gemini, etc.)
   ```python
   llm_method = gr.Dropdown(choices=['Qwen', 'Qwen2', 'Linly', 'Gemini', 'ChatGLM', 'ChatGPT', 'GPT4Free', 'QAnything', '直接回复 Direct Reply'], value='直接回复 Direct Reply', label='LLM 模型选择')
   ```

2. **ASR Selection**: Choose the speech recognition model
   ```python
   asr_method = gr.Radio(choices=['Whisper-tiny', 'Whisper-base', 'FunASR', 'OmniSenseVoice-quantize', 'OmniSenseVoice'], value='Whisper-base', label='语音识别模型选择')
   ```

3. **TTS Selection**: Choose the text-to-speech method
   ```python
   tts_method = gr.Radio(['Edge-TTS', 'PaddleTTS', 'GPT-SoVITS克隆声音', 'CosyVoice-SFT模式', 'CosyVoice-克隆翻译模式'], label="Text To Speech Method", value='Edge-TTS')
   ```

4. **TFG Selection**: Choose the talking face generation model
   ```python
   talker_method = gr.Radio(choices=['SadTalker', 'Wav2Lip', 'Wav2Lipv2', 'NeRFTalk'], value='SadTalker', label='数字人模型选择')
   ```

Sources: [webui.py:459-462](), [webui.py:452-456]()

### Parameter Controls

Various parameters can be adjusted to customize the output:

1. **Voice Parameters**:
   - Voice selection
   - Rate (speed)
   - Volume
   - Pitch

2. **Talker Parameters**:
   - Batch size
   - Image resolution
   - Preprocessing type
   - Pose style
   - Expression scale
   - FPS

Sources: [webui.py:399-446](), [webui.py:509-523]()

### Output Displays

The interface provides different output components:

1. **Video Output**: Displays the generated talking face video
   ```python
   video = gr.Video(label='数字人问答', scale=0.5)
   ```

2. **Audio Output**: Plays the synthesized speech
   ```python
   audio_output = gr.Audio(label="合成音频")
   ```

3. **Text Output**: Shows the text response from the LLM
   ```python
   chatbot = gr.Chatbot(height=400, show_copy_button=True)
   ```

Sources: [webui.py:500-502](), [webui.py:445-445](), [webui.py:534-534]()

## Implementation Details

### Key Functions

The WebUI implementation relies on several key functions that handle different aspects of the interaction:

1. **`Asr()`**: Handles speech recognition, transcribing audio inputs to text
   - Takes audio input and returns transcribed text
   - Supports multiple ASR models

2. **`TTS_response()`**: Converts text to speech
   - Supports Edge-TTS, PaddleTTS, GPT-SoVITS, and CosyVoice
   - Handles various voice parameters

3. **`LLM_response()`**: Generates responses from language models
   - Processes user queries
   - Integrates with different LLM models

4. **`Talker_response_img()`**: Generates talking face videos
   - Combines TTS output with face generation models
   - Handles image processing and animation generation

5. **`chat_response()`**: Manages multi-turn dialogues
   - Maintains conversation history
   - Provides streaming responses

Sources: [webui.py:53-62](), [webui.py:93-173](), [webui.py:182-214](), [webui.py:215-256](), [webui.py:258-266]()

### Gradio Components Organization

The interface is organized into logical sections:

```mermaid
graph TB
    subgraph "WebUI Layout"
        Header["Title and Description"]
        SettingsColumn["Settings Column"]
        InteractionColumn["Interaction Column"]
        OutputColumn["Output Column"]
        ExampleSection["Example Section"]
        
        SettingsColumn --> ModelSettings["Model Selection"]
        SettingsColumn --> ParameterSettings["Parameter Controls"]
        
        InteractionColumn --> TextInputArea["Text Input"]
        InteractionColumn --> VoiceInputArea["Voice Input"]
        InteractionColumn --> ControlButtons["Control Buttons"]
        
        OutputColumn --> VideoDisplay["Video Output"]
        OutputColumn --> TextDisplay["Text Output"]
        
        ControlButtons --> SubmitButton["Submit Button"]
        ControlButtons --> GenerateButton["Generate Video Button"]
        ControlButtons --> ClearButton["Clear History Button"]
    end
```

Sources: [webui.py:486-571](), [webui.py:575-658]()

### Dependencies

The WebUI has several key dependencies:

1. **Gradio**: The primary framework for creating the web interface
2. **PyTorch**: Required for model inference
3. **FFmpeg**: Used for video processing
4. **Various model-specific libraries**: For different LLM, ASR, TTS, and TFG components

All dependencies are listed in `requirements_webui.txt`.

Sources: [requirements_webui.txt:1-113]()

## Usage Guidelines

### Basic Interaction Flow

1. Choose the desired application variant:
   - Basic app for simple interactions
   - Image app for personalized avatars
   - Multi-turn app for conversations
   - Voice Clone app for custom voices

2. Select models and set parameters:
   - Choose LLM, ASR, TTS, and TFG models
   - Adjust voice and animation parameters

3. Input your question:
   - Type text in the input box, or
   - Record or upload voice through the audio component

4. Generate response:
   - Click the submit button
   - View the generated video response

### Recommended Configurations

| Use Case | Recommended Configuration |
|----------|---------------------------|
| Quick Testing | Basic app, Edge-TTS, Whisper-base, Direct Reply or Qwen |
| High-Quality | Image app, SadTalker, GPT-SoVITS, Qwen or ChatGPT |
| Extended Conversations | Multi-turn app, Edge-TTS, Qwen2 or Gemini |
| Custom Voice | Voice Clone app, GPT-SoVITS, Qwen |
| Video-based Animation | MuseTalk integration, Edge-TTS, Qwen |

Sources: [webui.py:470-484](), [app.py:180-199](), [app_multi.py:245-264](), [app_vits.py:203-223]()

## Technical Considerations

### Performance Optimization

- The WebUI includes functions for memory management and resource optimization:
  ```python
  def clear_memory():
      gc.collect()
      torch.cuda.empty_cache()
      torch.cuda.ipc_collect()
  ```

- Batch processing is used for TFG to improve performance
- Different model sizes can be selected based on available resources

Sources: [webui.py:63-76]()

### Browser Compatibility

The WebUI is designed to work with modern web browsers and has been tested with:
- Chrome
- Firefox
- Safari

### Security Considerations

- The WebUI runs locally by default
- SSL options are available for secure connections
- Model weights are loaded locally, minimizing external dependencies

Sources: [app.py:193-198](), [app_img.py:276-281](), [app_multi.py:258-264](), [app_vits.py:217-223]()

## Conclusion

The Linly-Talker WebUI provides a flexible and user-friendly interface for interacting with the digital human dialogue system. Through its various application variants and configurable components, it accommodates different use cases and user preferences. The Gradio-based implementation makes it accessible to users without requiring technical expertise, while still providing advanced options for customization.

---

