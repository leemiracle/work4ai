<!-- source: DeepWiki mcp.deepwiki.com · repo antgroup/echomimic · page 4 User Interfaces · fetched 2026-11-19 -->

# User Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [webgui.py](webgui.py)

</details>



This document describes the different interfaces available for interacting with the EchoMimic audio-driven portrait animation system. It covers the command-line interface (CLI), web-based graphical user interface (Web GUI), and third-party integrations. For information about the underlying pipelines that these interfaces use, see [Pipelines](#3).

## Overview of Available Interfaces

EchoMimic provides three main ways to interact with the system:

1. **Command Line Interface (CLI)** - For users who prefer script-based operation with maximum control over parameters
2. **Web GUI (Gradio)** - For users who prefer a graphical interface for more intuitive operation
3. **ComfyUI Integration** - For users who want to integrate EchoMimic into ComfyUI workflows

```mermaid
flowchart TD
    subgraph "User Interfaces"
        CLI["Command Line Interface\n(infer_*.py scripts)"]
        WebGUI["Web GUI\n(webgui.py)"]
        ComfyUI["ComfyUI Integration\n(External Repository)"]
    end
    
    User --> CLI
    User --> WebGUI
    User --> ComfyUI
    
    subgraph "Inference Pipelines"
        A2V["Audio2VideoPipeline"]
        AP2V["AudioPose2VideoPipeline"]
        A2VA["Audio2VideoPipeline\n(Accelerated)"]
        AP2VA["AudioPose2VideoPipeline\n(Accelerated)"]
    end
    
    CLI --> A2V
    CLI --> AP2V
    CLI --> A2VA
    CLI --> AP2VA
    WebGUI --> A2V
    WebGUI --> AP2V
    ComfyUI --> A2V
    ComfyUI --> AP2V
    
    A2V & AP2V & A2VA & AP2VA --> Output["Generated Animation"]
```

Sources: [README.md:203-252]()

## Command Line Interface (CLI)

The command line interface consists of several Python scripts that serve as entry points for different animation tasks.

### Available CLI Scripts

| Script | Purpose | Config File |
|--------|---------|-------------|
| `infer_audio2vid.py` | Standard audio-driven animation | `configs/prompts/animation.yaml` |
| `infer_audio2vid_pose.py` | Audio + pose-driven animation | `configs/prompts/animation_pose.yaml` |
| `infer_audio2vid_acc.py` | Accelerated audio-driven animation | `configs/prompts/animation_acc.yaml` |
| `infer_audio2vid_pose_acc.py` | Accelerated audio + pose-driven animation | `configs/prompts/animation_pose_acc.yaml` |
| `demo_motion_sync.py` | Motion alignment between reference image and video | N/A |

### Usage Examples

Basic audio-driven animation:
```bash
python -u infer_audio2vid.py
```

Audio + pose-driven animation:
```bash
python -u infer_audio2vid_pose.py
```

To run with your own images and audio, edit the corresponding config file. For example, for `infer_audio2vid.py`:

1. Edit `configs/prompts/animation.yaml`
2. Add your test case by adding:
   ```yaml
   test_cases:
     "path/to/your/image":
       - "path/to/your/audio"
   ```
3. Run the script as above

### Configuration Options

Each script uses a YAML configuration file that contains:
- Model paths
- Inference parameters
- Test cases (image and audio path pairs)

```mermaid
flowchart LR
    subgraph "Command Line Scripts"
        infer_audio2vid["infer_audio2vid.py"]
        infer_audio2vid_pose["infer_audio2vid_pose.py"]
        infer_audio2vid_acc["infer_audio2vid_acc.py"]
        infer_audio2vid_pose_acc["infer_audio2vid_pose_acc.py"]
        demo_motion_sync["demo_motion_sync.py"]
    end
    
    subgraph "Config Files"
        animation["animation.yaml"]
        animation_pose["animation_pose.yaml"]
        animation_acc["animation_acc.yaml"]
        animation_pose_acc["animation_pose_acc.yaml"]
    end
    
    infer_audio2vid --> animation
    infer_audio2vid_pose --> animation_pose
    infer_audio2vid_acc --> animation_acc
    infer_audio2vid_pose_acc --> animation_pose_acc
    
    subgraph "Pipeline Instances"
        Audio2Video["Audio2VideoPipeline.__call__()"]
        AudioPose2Video["AudioPose2VideoPipeline.__call__()"]
    end
    
    infer_audio2vid & infer_audio2vid_acc --> Audio2Video
    infer_audio2vid_pose & infer_audio2vid_pose_acc --> AudioPose2Video
    
    Audio2Video & AudioPose2Video --> Output["Generated Video Files"]
```

Sources: [README.md:203-243]()

## Web GUI (Gradio Interface)

The Web GUI provides a graphical interface using Gradio, making it easier for users without programming experience to use EchoMimic.

### Running the Web GUI

```bash
python -u webgui.py --server_port=3000
```

The Web GUI will then be accessible through a web browser at http://localhost:3000 (or whichever port you specify).

### Interface Components

The Web GUI interface includes:

1. **Input Section**:
   - Reference Image uploader
   - Audio file uploader

2. **Output Section**:
   - Generated video display

3. **Configuration Section** (collapsible):
   - Width and Height sliders
   - Length slider (maximum frames)
   - Seed control
   - Face mask and crop dilation ratio controls
   - Context frames and overlap settings
   - CFG (Classifier-Free Guidance) slider
   - Steps slider (diffusion steps)
   - Sample rate and FPS controls
   - Device selection (CUDA/CPU)

4. **Generate Button**:
   - Processes inputs and generates the animated video

```mermaid
classDiagram
    class WebGUI {
        +process_video()
        +generate_video()
    }
    
    class InputSection {
        +uploaded_img
        +uploaded_audio
    }
    
    class ConfigSection {
        +width
        +height
        +length
        +seed
        +facemask_dilation_ratio
        +facecrop_dilation_ratio
        +context_frames
        +context_overlap
        +cfg
        +steps
        +sample_rate
        +fps
        +device
    }
    
    class OutputSection {
        +output_video
    }
    
    class Pipeline {
        +Audio2VideoPipeline.__call__()
    }
    
    WebGUI --> InputSection
    WebGUI --> ConfigSection
    WebGUI --> OutputSection
    WebGUI --> Pipeline
    Pipeline --> OutputSection
```

### Web GUI Workflow

1. User uploads a reference image and audio file
2. User adjusts configuration parameters (or keeps defaults)
3. User clicks "Generate Video" button
4. System detects and crops the face in the reference image
5. System processes the audio and applies it to animate the reference image
6. Generated video is displayed and can be downloaded

Sources: [webgui.py:1-270]()

## ComfyUI Integration

ComfyUI is a node-based UI for Stable Diffusion and other generative AI models. EchoMimic provides integration with ComfyUI through a separate extension repository.

### Features

- Node-based workflow for EchoMimic animations
- Integration with other ComfyUI nodes for pre/post-processing
- Visual workflow creation rather than script editing

### Availability

The ComfyUI integration is available as a third-party extension at: https://github.com/smthemex/ComfyUI_EchoMimic

```mermaid
flowchart TD
    subgraph "ComfyUI Interface"
        RefImageNode["Reference Image Node"]
        AudioNode["Audio Input Node"]
        EchoMimicNode["EchoMimic Processing Node"]
        ConfigNode["Configuration Node"]
        OutputNode["Video Output Node"]
    end
    
    RefImageNode --> EchoMimicNode
    AudioNode --> EchoMimicNode
    ConfigNode --> EchoMimicNode
    EchoMimicNode --> OutputNode
    
    subgraph "EchoMimic Core"
        Audio2VideoPipeline["Audio2VideoPipeline"]
        AudioPose2VideoPipeline["AudioPose2VideoPipeline"]
    end
    
    EchoMimicNode --> Audio2VideoPipeline
    EchoMimicNode --> AudioPose2VideoPipeline
```

Sources: [README.md:39]()

## Relationship Between User Interfaces and Core Components

All user interfaces ultimately connect to the same underlying pipeline components, differing only in how they accept input and present output.

```mermaid
flowchart TD
    subgraph "User Interfaces"
        CLI["Command Line Interface"]
        WebGUI["Web GUI (Gradio)"]
        ComfyUI["ComfyUI Integration"]
    end
    
    subgraph "Entry Points"
        infer_scripts["Inference Scripts\n(infer_audio2vid.py, etc.)"]
        webgui_py["webgui.py"]
        comfyui_adapter["ComfyUI Adapter"]
    end
    
    subgraph "Core Components"
        VAE["VAE Encoder/Decoder"]
        RefUNet["Reference UNet"]
        DenoiseUNet["Denoising UNet"]
        AudioProc["Audio Processor"]
        FaceLocator["Face Locator"]
    end
    
    subgraph "Pipelines"
        A2V["Audio2VideoPipeline"]
        AP2V["AudioPose2VideoPipeline"]
    end
    
    CLI --> infer_scripts
    WebGUI --> webgui_py
    ComfyUI --> comfyui_adapter
    
    infer_scripts --> A2V
    infer_scripts --> AP2V
    webgui_py --> A2V
    comfyui_adapter --> A2V
    comfyui_adapter --> AP2V
    
    A2V & AP2V --> VAE
    A2V & AP2V --> RefUNet
    A2V & AP2V --> DenoiseUNet
    A2V & AP2V --> AudioProc
    A2V & AP2V --> FaceLocator
```

### Data Flow Through User Interfaces

Regardless of which interface is used, the data flow follows a similar pattern:

1. Reference image and audio inputs are provided
2. Configuration parameters are specified
3. Face detection and cropping are performed
4. Audio features are extracted
5. The animation pipeline is executed
6. The generated video is rendered

The primary differences between interfaces are:
- CLI: Configured through YAML files and command-line arguments
- Web GUI: Configured through interactive UI elements
- ComfyUI: Configured through node connections and properties

Sources: [README.md:203-252](), [webgui.py:1-270]()

---

