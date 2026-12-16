<!-- source: DeepWiki mcp.deepwiki.com · repo TMElyralab/MuseTalk · page 5 User Interfaces · fetched 2026-11-12 -->

# User Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- app.py
- inference.sh

</details>



This page documents the user interfaces available in MuseTalk for generating lip-synced videos. MuseTalk provides two primary interfaces: a Command Line Interface (CLI) for batch processing and a Gradio Web Interface for interactive use. For information about the underlying inference modes, see [Inference Modes](#4).

## Interface Overview

MuseTalk offers two distinct interfaces designed for different usage scenarios:

1. **Command Line Interface**: A script-based approach for both normal and real-time inference modes, ideal for batch processing and integration into existing workflows.

2. **Gradio Web Interface**: An interactive web-based UI that provides visual feedback and parameter adjustments in real-time, designed for users who prefer a graphical interface.

### Interface Architecture

```mermaid
graph TD
    User["User"]
    
    subgraph "User Interfaces"
        CLI["Command Line Interface\n(inference.sh)"]
        WebUI["Gradio Web Interface\n(app.py)"]
    end
    
    subgraph "Inference Engines"
        NormalInf["Normal Inference\n(scripts.inference)"]
        RealtimeInf["Realtime Inference\n(scripts.realtime_inference)"]
    end
    
    subgraph "Configuration"
        TestConfig["test.yaml"]
        RealtimeConfig["realtime.yaml"]
    end
    
    subgraph "Core Models"
        UNet["UNet Model"]
        VAE["VAE"]
        Whisper["Whisper"]
        FaceParsing["Face Parsing"]
    end
    
    User --> CLI
    User --> WebUI
    
    CLI --> NormalInf
    CLI --> RealtimeInf
    WebUI --> RealtimeInf
    
    NormalInf --> TestConfig
    RealtimeInf --> RealtimeConfig
    
    NormalInf --> UNet
    NormalInf --> VAE
    NormalInf --> Whisper
    NormalInf --> FaceParsing
    
    RealtimeInf --> UNet
    RealtimeInf --> VAE
    RealtimeInf --> Whisper
    RealtimeInf --> FaceParsing
```

Sources: [inference.sh:1-72](), [app.py:1-570]()

## Command Line Interface

The command line interface is implemented via the `inference.sh` script (or equivalent batch file for Windows). It provides a simple way to run both normal and real-time inference with different versions of the MuseTalk model.

### Usage

```
sh inference.sh <version> <mode>
```

For Windows:
```
inference.sh <version> <mode>
```

### Parameters

| Parameter | Description | Valid Values |
|-----------|-------------|--------------|
| `version` | Model version to use | `v1.0`, `v1.5` |
| `mode` | Inference mode | `normal`, `realtime` |

### Workflow

```mermaid
sequenceDiagram
    participant User
    participant InferenceScript as "inference.sh"
    participant PythonModule as "Python Module"
    participant ConfigFile as "Configuration File"
    participant Models as "MuseTalk Models"
    participant Output as "Output Directory"
    
    User->>InferenceScript: "Run with version and mode"
    Note over InferenceScript: "Validate inputs"
    InferenceScript->>InferenceScript: "Set paths and arguments"
    
    alt Normal Mode
        InferenceScript->>PythonModule: "Run scripts.inference"
        PythonModule->>ConfigFile: "Load test.yaml"
    else Realtime Mode
        InferenceScript->>PythonModule: "Run scripts.realtime_inference"
        PythonModule->>ConfigFile: "Load realtime.yaml"
    end
    
    PythonModule->>Models: "Load model weights"
    PythonModule->>PythonModule: "Process video and audio"
    PythonModule->>PythonModule: "Generate lip-synced frames"
    PythonModule->>Output: "Save results"
    Output->>User: "Final video returned"
```

Sources: [inference.sh:8-72]()

### Examples

#### Normal Inference

**Linux:**
```bash
sh inference.sh v1.5 normal
```

**Windows:**
```batch
python -m scripts.inference --inference_config configs\inference\test.yaml --result_dir results\test --unet_model_path models\musetalkV15\unet.pth --unet_config models\musetalkV15\musetalk.json --version v15 --ffmpeg_path ffmpeg-master-latest-win64-gpl-shared\bin
```

#### Real-time Inference

**Linux:**
```bash
sh inference.sh v1.5 realtime
```

**Windows:**
```batch
python -m scripts.realtime_inference --inference_config configs\inference\realtime.yaml --result_dir results\realtime --unet_model_path models\musetalkV15\unet.pth --unet_config models\musetalkV15\musetalk.json --version v15 --fps 25 --ffmpeg_path ffmpeg-master-latest-win64-gpl-shared\bin
```

Sources: [README.md:271-327](), [inference.sh:50-72]()

## Gradio Web Interface

The Gradio Web Interface provides an interactive environment for users to easily adjust input parameters and visualize results. It's implemented in `app.py` and offers a more user-friendly experience compared to the command line interface.

### Starting the Interface

To launch the Gradio interface:

```bash
python app.py [options]
```

#### Command Line Options

| Option | Description | Default |
|--------|-------------|---------|
| `--ffmpeg_path` | Path to FFmpeg executable | `ffmpeg-master-latest-win64-gpl-shared\bin` |
| `--ip` | IP address to bind to | `127.0.0.1` |
| `--port` | Port to bind to | `7860` |
| `--share` | Create a public link | `False` |
| `--use_float16` | Use half-precision for faster inference | `False` |

Sources: [app.py:400-406](), [app.py:564-570]()

### Interface Components

```mermaid
graph TD
    subgraph "Gradio Web Interface"
        Upload["Upload Section"]
        Parameters["Parameter Controls"]
        Preview["Preview Section"]
        ActionButtons["Action Buttons"]
        Results["Results Section"]
    end
    
    Upload --> |"Contains"| AudioUpload["Audio Upload"]
    Upload --> |"Contains"| VideoUpload["Video Upload"]
    
    Parameters --> |"Contains"| BBoxShift["BBox_shift Slider"]
    Parameters --> |"Contains"| ExtraMargin["Extra Margin Slider"]
    Parameters --> |"Contains"| ParsingMode["Parsing Mode Radio"]
    Parameters --> |"Contains"| CheekWidths["Cheek Width Sliders"]
    
    ActionButtons --> |"Contains"| DebugButton["Test Inpainting Button"]
    ActionButtons --> |"Contains"| GenerateButton["Generate Button"]
    
    Preview --> |"Contains"| DebugImage["Debug Image Display"]
    Preview --> |"Contains"| ParameterInfo["Parameter Information"]
    
    Results --> |"Contains"| OutputVideo["Output Video Player"]
    
    DebugButton --> DebugImage
    DebugButton --> ParameterInfo
    GenerateButton --> OutputVideo
```

Sources: [app.py:479-548]()

### User Workflow

```mermaid
sequenceDiagram
    participant User
    participant GradioUI as "Gradio UI"
    participant DebugProcess as "Debug Inpainting Process"
    participant InferenceProcess as "Full Inference Process"
    participant VideoProcessor as "Video Processor"
    
    User->>GradioUI: "Upload reference video"
    User->>GradioUI: "Upload driving audio"
    GradioUI->>VideoProcessor: "Convert video to 25fps"
    VideoProcessor->>GradioUI: "Return processed video"
    
    User->>GradioUI: "Set parameters (BBox_shift, margins, etc.)"
    User->>GradioUI: "Click 'Test Inpainting'"
    GradioUI->>DebugProcess: "debug_inpainting() function"
    Note over DebugProcess: "Process only first frame"
    DebugProcess->>GradioUI: "Return preview image"
    DebugProcess->>GradioUI: "Return parameter info"
    
    User->>GradioUI: "Adjust parameters if needed"
    User->>GradioUI: "Click 'Generate'"
    GradioUI->>InferenceProcess: "inference() function"
    Note over InferenceProcess: "Process full video"
    InferenceProcess->>GradioUI: "Return output video"
    GradioUI->>User: "Display final result"
```

Sources: [app.py:36-386](), [app.py:522-548]()

### Key Features

1. **Parameter Adjustment**
   - `BBox_shift`: Controls face detection bounding box positioning
   - `Extra Margin`: Adjusts the movement range of the jaw
   - `Parsing Mode`: Selects between "jaw" and "raw" blending modes
   - `Left/Right Cheek Width`: Controls the range of cheek editing

2. **Two-Step Processing**
   - **Test Inpainting**: Processes only the first frame to preview results without generating the full video
   - **Generate**: Processes the entire video with current parameters

3. **Performance Options**
   - `--use_float16` flag enables half-precision computation for faster inference on limited hardware

Sources: [app.py:36-123](), [app.py:184-386](), [app.py:407-417]()

### Interface Implementation

The Gradio interface is built with the following key components:

1. **Model Loading**:
   - Loads VAE, UNet, and position encoding models
   - Initializes audio processor and Whisper model
   - Optionally converts models to half-precision (float16) for faster inference

2. **Processing Functions**:
   - `debug_inpainting()`: Processes only the first frame with current parameters
   - `inference()`: Processes the entire video with full pipeline
   - `check_video()`: Converts input videos to 25fps

3. **UI Layout**:
   - Two columns: controls on left, preview/results on right
   - Input sections for audio and video upload
   - Parameter adjustment sliders and radio buttons
   - Debug and generate buttons
   - Display areas for debug image and final video

Sources: [app.py:391-429](), [app.py:479-548]()

## Interface Selection Guide

| Feature | Command Line Interface | Gradio Web Interface |
|---------|------------------------|----------------------|
| **Best for** | Batch processing, scripts, automation | Interactive adjustment, visual feedback |
| **Learning curve** | Steeper (requires command line knowledge) | Gentle (intuitive visual interface) |
| **Parameter tuning** | Requires multiple runs | Real-time preview with Test Inpainting |
| **Processing modes** | Normal and real-time | Primarily designed for normal mode |
| **Integration** | Easy to integrate in pipelines | Standalone application |
| **Resource usage** | Lower overhead | Additional overhead for web server |

### When to Use Each Interface

- **Use Command Line Interface when:**
  - Processing multiple videos in batch
  - Integrating into automated workflows
  - Working on systems with limited GUI capabilities
  - Maximum performance is required

- **Use Gradio Web Interface when:**
  - Fine-tuning parameters for optimal results
  - Learning the system capabilities
  - Demonstrating the technology to others
  - Visual feedback is important

Sources: [README.md:333-344](), [app.py:478-480]()

---

