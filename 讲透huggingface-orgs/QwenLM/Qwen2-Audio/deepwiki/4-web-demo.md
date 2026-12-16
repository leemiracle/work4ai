<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen2-Audio · page 4 Web Demo · fetched 2026-11-18 -->

# Web Demo

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demo/demo.sh](demo/demo.sh)
- [demo/requirements_web_demo.txt](demo/requirements_web_demo.txt)
- [demo/web_demo_audio.py](demo/web_demo_audio.py)

</details>



The Qwen2-Audio Web Demo provides an interactive graphical interface for testing and experimenting with the Qwen2-Audio models. It allows users to engage with the model through voice chat and audio analysis capabilities without writing code. This document explains how to set up, run, and use the web demo interface.

For information about model usage in code, see [Usage Guide](#3). For installation instructions, see [Installation & Setup](#2).

## 1. Overview

The web demo is built using Gradio and modelscope_studio to create an intuitive chat interface that supports both text and audio inputs. By default, it uses the instruction-tuned model (Qwen2-Audio-7B-Instruct) and provides features for uploading audio files, recording via microphone, and engaging in interactive conversations.

```mermaid
flowchart TD
    User["User"] --> Interface["Web Interface\n(Gradio UI)"]
    Interface --> InputHandling["Input Handling\n(Text + Audio)"]
    InputHandling --> ModelProcessing["Model Processing\nQwen2AudioForConditionalGeneration"]
    ModelProcessing --> ResponseGeneration["Response Generation"]
    ResponseGeneration --> Interface
```

Sources: [demo/web_demo_audio.py:103-145]()

## 2. System Requirements

The web demo has minimal dependencies but requires Python and the following packages:

| Requirement | Version | Purpose |
|-------------|---------|---------|
| gradio | 4.31.3 | Web interface framework |
| modelscope-studio | latest | Enhanced UI components |
| transformers | latest | Model loading and inference |
| torch | latest | Tensor operations and model execution |
| librosa | latest | Audio processing |

Sources: [demo/requirements_web_demo.txt:1-2](), [demo/web_demo_audio.py:1-4]()

## 3. Installation

1. Clone the repository:
   ```bash
   git clone https://github.com/QwenLM/Qwen2-Audio.git
   cd Qwen2-Audio
   ```

2. Install the required dependencies:
   ```bash
   pip install -r demo/requirements_web_demo.txt
   pip install transformers torch librosa
   ```

Sources: [demo/requirements_web_demo.txt:1-2]()

## 4. Running the Web Demo

### 4.1 Simple Launch

To start the web demo with default settings:

```bash
python demo/web_demo_audio.py
```

This will:
- Load the Qwen2-Audio-7B-Instruct model
- Launch the interface on http://127.0.0.1:8000
- Use GPU acceleration if available

Sources: [demo/web_demo_audio.py:146-164]()

### 4.2 Launch Options

The web demo provides several command-line options for customization:

| Option | Description | Default |
|--------|-------------|---------|
| `-c`, `--checkpoint-path` | Model checkpoint path | Qwen/Qwen2-Audio-7B-Instruct |
| `--cpu-only` | Run without GPU acceleration | False |
| `--inbrowser` | Open in browser automatically | False |
| `--server-port` | Port for the web server | 8000 |
| `--server-name` | Server address | 127.0.0.1 |

Example with custom settings:
```bash
python demo/web_demo_audio.py --checkpoint-path "path/to/custom/model" --server-port 8080 --inbrowser
```

Sources: [demo/web_demo_audio.py:10-23](), [demo/web_demo_audio.py:140-145]()

### 4.3 Distributed Launch

For advanced users, the repository provides a script to launch the demo in distributed mode:

```bash
bash demo/demo.sh
```

This script sets up distributed processing across multiple GPUs or nodes, which can be useful for handling larger models or higher traffic.

```mermaid
flowchart LR
    Start["demo.sh"] --> SetEnv["Set Environment\nVariables"]
    SetEnv --> LaunchDist["torch.distributed.launch"]
    LaunchDist --> WebDemo["web_demo_audio.py"]
    WebDemo --> GradioInterface["Gradio Interface\n(Port 9001)"]
```

Sources: [demo/demo.sh:1-14]()

## 5. Web Interface Components

The web interface is composed of several key components that facilitate interaction with the Qwen2-Audio model:

```mermaid
flowchart TD
    WebUI["Web UI"] --> Header["Header\n(Logo and Links)"]
    WebUI --> Chatbot["Chatbot Display\n(mgr.Chatbot)"]
    WebUI --> InputArea["Input Area\n(mgr.MultimodalInput)"]
    WebUI --> Controls["Control Buttons"]
    
    InputArea --> TextInput["Text Input"]
    InputArea --> AudioUpload["Audio Upload\n(upload_button_props)"]
    InputArea --> Microphone["Microphone Input\n(sources=['microphone'])"]
    
    Controls --> ClearButton["Clear History Button\n(empty_bin)"]
    Controls --> RegenerateButton["Regenerate Button\n(regen_btn)"]
```

Sources: [demo/web_demo_audio.py:104-138]()

## 6. User Interaction Flow

The following diagram illustrates the flow of interactions in the web demo:

```mermaid
sequenceDiagram
    participant User
    participant WebUI as Web Interface
    participant Processor as AutoProcessor
    participant Model as Qwen2AudioForConditionalGeneration
    
    User->>WebUI: Enter text or upload audio
    WebUI->>WebUI: add_text() or add_file()
    WebUI->>Processor: apply_chat_template()
    Note over Processor: Formats conversation history
    WebUI->>Processor: Process audio with librosa
    Processor->>Model: Generate response
    Model->>Processor: Return generated_ids
    Processor->>WebUI: batch_decode() response
    WebUI->>User: Display response in chatbot
```

Sources: [demo/web_demo_audio.py:26-40](), [demo/web_demo_audio.py:70-100]()

## 7. Key Features

### 7.1 Multimodal Input

The web demo supports multiple input modes:

1. **Text-only input**: Type questions or instructions in the text box
2. **Audio upload**: Upload audio files for analysis or transcription
3. **Microphone recording**: Record voice directly through the browser

The `MultimodalInput` component consolidates these input methods into a single interface element.

Sources: [demo/web_demo_audio.py:120-126](), [demo/web_demo_audio.py:26-40]()

### 7.2 Conversation Management

The demo maintains conversation history through the following mechanisms:

1. **Task History**: Stores structured conversation data for the model
2. **Chatbot Display**: Presents conversation in a user-friendly format
3. **Clear History**: Resets the conversation state
4. **Regenerate**: Allows regenerating the last response

Sources: [demo/web_demo_audio.py:55-67](), [demo/web_demo_audio.py:127-138]()

## 8. Technical Implementation

### 8.1 Model Loading and Processing

The web demo loads the Qwen2-Audio model and processor using the Hugging Face Transformers library:

```mermaid
flowchart LR
    Start["Main"] --> LoadModel["Load Model\nQwen2AudioForConditionalGeneration"]
    Start --> LoadProcessor["Load Processor\nAutoProcessor"]
    LoadModel --> ConfigureGen["Configure Generation\nmax_new_tokens=2048"]
    LoadModel --> LaunchDemo["Launch Demo\n_launch_demo()"]
```

The model is loaded with automatic device mapping (GPU if available) and configured with appropriate generation parameters.

Sources: [demo/web_demo_audio.py:148-164]()

### 8.2 Input Processing Pipeline

When a user submits input, the following processes occur:

1. Text and audio inputs are captured and structured
2. The conversation history is updated
3. The processor formats the conversation using the chat template
4. Audio files are loaded and processed with librosa
5. The model generates a response
6. The response is decoded and displayed

Sources: [demo/web_demo_audio.py:70-100]()

## 9. Troubleshooting

If you encounter issues with the web demo, try the following:

1. **Model loading errors**: Ensure you have sufficient GPU memory or use `--cpu-only` option
2. **Audio processing issues**: Verify that librosa is properly installed
3. **Port conflicts**: Change the server port with `--server-port`
4. **Interface not loading**: Check network settings and try `--server-name 0.0.0.0` for external access

## 10. Examples

The web demo supports various use cases:

1. **Voice-only chat**: Speak into the microphone and receive text responses
2. **Audio analysis**: Upload audio files and ask questions about them
3. **Mixed mode**: Combine audio uploads with text questions

Sources: [demo/web_demo_audio.py:26-47]()

## 11. Summary

The Qwen2-Audio Web Demo provides an accessible way to interact with the Qwen2-Audio models without writing code. It supports multimodal inputs including text, uploaded audio files, and microphone recordings. The interface is built with Gradio and modelscope_studio, offering a user-friendly experience for testing and demonstrating the model's capabilities.

---

