<!-- source: DeepWiki mcp.deepwiki.com · repo antgroup/echomimic_v2 · page 4 Usage Guide · fetched 2026-11-12 -->

# Usage Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- configs/prompts/infer_acc.yaml

</details>



This guide provides detailed instructions on how to use EchoMimicV2 for generating audio-driven semi-body human animations. It covers the various inference methods available in the system, including standard inference, accelerated inference, and the Gradio web interface. For installation instructions, please refer to [Installation and Setup](#2).

## Overview of Usage Process

EchoMimicV2 generates animated videos by combining three key inputs:
1. A reference image (the person to be animated)
2. An audio file (speech that drives the animation)
3. Pose data (to guide the motion)

The system processes these inputs through a specialized pipeline to produce a realistic animation of the person speaking and moving according to the audio.

```mermaid
flowchart LR
    subgraph "Inputs"
        A["Reference Image"] 
        B["Audio File"]
        C["Pose Data"]
    end
    
    subgraph "EchoMimicV2"
        D["Processing Pipeline"]
    end
    
    subgraph "Output"
        E["Animated Video"]
    end
    
    A --> D
    B --> D
    C --> D
    D --> E
```

Sources: [README.md:212-221]()

## Input Requirements

### Reference Images
Reference images should be high-quality portraits of a person from approximately waist or chest up, ideally with a neutral background. The system works best with clear, front-facing images.

### Audio Files
EchoMimicV2 supports various audio formats (WAV, MP3, etc.). The system has been trained on both English and Mandarin Chinese audio, but may work with other languages as well.

### Pose Data
Pose data can be provided as a sequence of pose keypoints extracted from an existing video. This guides the motion of the animated character.

## Inference Methods

EchoMimicV2 offers three main methods for generating animations:

| Method | Script | Speed | Memory Usage | Interface |
|--------|--------|-------|--------------|-----------|
| Standard Inference | infer.py | Normal | Standard | Command-line |
| Accelerated Inference | infer_acc.py | ~9x faster | Standard | Command-line |
| Gradio UI | app.py | Normal | Standard | Web browser |

Sources: [README.md:213-225]()

### Configuration Files

All inference methods use configuration files to specify model paths and test cases. These are YAML files located in the `configs/` directory.

```mermaid
graph TD
    subgraph "Configuration Files"
        A["configs/prompts/infer.yaml"]
        B["configs/prompts/infer_acc.yaml"]
        C["configs/inference/inference_v2.yaml"]
    end
    
    subgraph "Inference Scripts"
        D["infer.py"]
        E["infer_acc.py"]
        F["app.py"]
    end
    
    A --> D
    B --> E
    C --> D
    C --> E
    A -.-> F
    B -.-> F
```

Sources: [configs/prompts/infer_acc.yaml:1-14]()

## Using Standard Inference

The standard inference pipeline provides the basic functionality of EchoMimicV2 and is suitable for most use cases.

### Command

```bash
python infer.py --config='./configs/prompts/infer.yaml'
```

### Configuration

The configuration file (`infer.yaml`) specifies:
- Paths to pretrained models
- Input test cases (reference images, audio files, and pose data)
- Inference parameters

For more details on standard inference configuration, see [Standard Inference](#4.1).

Sources: [README.md:220-221]()

## Using Accelerated Inference

The accelerated inference pipeline provides significantly faster generation (approximately 9x speed improvement) compared to the standard pipeline.

### Command

```bash
python infer_acc.py --config='./configs/prompts/infer_acc.yaml'
```

### Configuration

The accelerated inference configuration file (`infer_acc.yaml`) includes:
- Paths to optimized models
- Weight data type (fp16 for faster computation)
- Test cases for generation

For detailed information on accelerated inference, see [Accelerated Inference](#4.2).

Sources: [README.md:223-225](), [configs/prompts/infer_acc.yaml:1-42]()

## Using the Gradio UI

The Gradio web interface provides a user-friendly way to interact with EchoMimicV2 without needing to edit configuration files.

### Command

```bash
python app.py
```

This will start a local web server, and the UI can be accessed through a web browser.

### Interface Components

The Gradio UI allows users to:
- Upload a reference image
- Upload an audio file
- Select or upload pose data
- Configure generation parameters
- Generate and preview the animation

For more information on using the Gradio UI, see [Gradio UI](#4.3).

Sources: [README.md:216-217]()

## Test Case Configuration

Test cases are specified in the configuration files and consist of a reference image path paired with audio and pose data:

```mermaid
graph TD
    subgraph "Test Case Structure"
        A["Reference Image Path"] --> B["Audio File Path"]
        A --> C["Pose Data Directory"]
    end
```

Example from configuration file:

```yaml
test_cases:
  "./assets/halfbody_demo/refimag/natural_bk_openhand/0014.png":
    - "./assets/halfbody_demo/audio/chinese/echomimicv2_woman.wav"
    - "./assets/halfbody_demo/pose/01/"
```

Sources: [configs/prompts/infer_acc.yaml:17-42]()

## Inference Pipeline Flow

The following diagram illustrates the flow of data through the inference pipeline:

```mermaid
sequenceDiagram
    participant User
    participant InferScript as "Inference Script"
    participant Pipeline as "EchoMimicV2Pipeline"
    participant OutputGen as "Output Generator"
    
    User->>InferScript: Run with config
    InferScript->>Pipeline: Process reference image
    InferScript->>Pipeline: Process audio file
    InferScript->>Pipeline: Process pose data
    
    Pipeline->>Pipeline: Initialize pipeline components
    
    loop For each test case
        Pipeline->>Pipeline: Generate animation frames
        Pipeline->>OutputGen: Create video
        OutputGen->>OutputGen: Add audio to video
        OutputGen->>User: Return final animation
    end
```

Sources: [README.md:218-225]()

## Example Workflow

A typical workflow for using EchoMimicV2 involves:

1. **Prepare Inputs**:
   - Select or create a reference image of the person to animate
   - Prepare an audio file with the desired speech
   - Select or extract pose data to guide the motion

2. **Choose Inference Method**:
   - Use standard inference for high-quality output
   - Use accelerated inference for faster generation
   - Use the Gradio UI for interactive experimentation

3. **Configure and Run**:
   - Edit the appropriate configuration file or use the UI
   - Run the selected inference script
   - Wait for generation to complete

4. **Review Output**:
   - The final animation will be saved as a video file with the original audio

For more detailed information on specific aspects of using EchoMimicV2, please refer to the following pages:
- [Standard Inference](#4.1) - Detailed guide on using the standard inference pipeline
- [Accelerated Inference](#4.2) - Information on the faster inference options
- [Gradio UI](#4.3) - Guide to using the web interface
- [Data Preparation](#5) - Detailed instructions on preparing input data

---

