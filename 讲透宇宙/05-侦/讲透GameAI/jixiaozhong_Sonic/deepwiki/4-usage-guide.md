<!-- source: DeepWiki mcp.deepwiki.com · repo jixiaozhong/Sonic · page 4 Usage Guide · fetched 2026-11-12 -->

# Usage Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- demo.py
- demo.sh

</details>



This document provides comprehensive instructions on how to use the Sonic audio-driven portrait animation system after installation. For installation instructions, see the [Installation Guide](#3).

## Basic Usage Flow

At its core, Sonic transforms a still portrait image into an animated video synchronized with provided audio input. The basic workflow follows this pattern:

```mermaid
flowchart LR
    subgraph "Inputs"
        img["Input Portrait Image"]
        audio["Input Audio File"]
    end
    
    subgraph "Processing"
        detect["Face Detection"]
        crop["Optional Image Cropping"]
        animate["Audio-driven Animation"]
    end
    
    subgraph "Output"
        video["Animated Video"]
    end
    
    img --> detect
    detect --> crop
    crop --> animate
    audio --> animate
    animate --> video
```

Sources: [demo.py:17-26]()

## Command Line Interface

The simplest way to use Sonic is through its command-line interface via the `demo.py` script.

### Basic Command Syntax

```
python3 demo.py <image_path> <audio_path> <output_path> [options]
```

Where:
- `<image_path>`: Path to the input portrait image
- `<audio_path>`: Path to the input audio file
- `<output_path>`: Path where the generated video will be saved

Sources: [demo.py:7-10](), [demo.sh:1-4]()

### Optional Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--dynamic_scale` | float | 1.0 | Controls the intensity of facial movements in response to audio |
| `--crop` | flag | False | When set, automatically crops the image to the detected face region |
| `--seed` | integer | None | Random seed for reproducible results |

Sources: [demo.py:11-13]()

### Example Usage

Here's a complete example from the demo script:

```bash
python3 demo.py \
'examples/image/anime1.png' \
'examples/wav/sing_female.wav' \
'examples/results/anime1-sing_female.mp4'
```

This command takes an anime portrait image, applies a female singing audio track, and saves the resulting animation to the specified output path.

Sources: [demo.sh:1-4]()

```mermaid
flowchart TD
    subgraph "Command Line Interface"
        demo["demo.py"]
        args["Arguments:
        image_path
        audio_path
        output_path
        --dynamic_scale
        --crop
        --seed"]
    end
    
    subgraph "Sonic Pipeline"
        pre["pipe.preprocess()
        Face detection"]
        crop["pipe.crop_image()
        Optional image cropping"]
        proc["pipe.process()
        Animation generation"]
    end
    
    demo --> args
    args --> pre
    pre --> |"If --crop flag"|crop
    pre --> |"Otherwise"|proc
    crop --> proc
    
    proc --> output["Output video"]
```

Sources: [demo.py:4-26]()

## Processing Parameters

When using the Sonic system through the command line, several important parameters affect the generation process:

### Face Detection and Cropping

During preprocessing, Sonic detects faces in the input image. You can adjust how tightly the face is cropped using:

```
face_info = pipe.preprocess(image_path, expand_ratio=0.5)
```

The `expand_ratio` parameter controls how much area around the detected face is included in the crop. A higher value includes more of the surrounding area.

Sources: [demo.py:18]()

### Animation Generation Parameters

The main processing function accepts several parameters that affect the quality and style of the generated animation:

```
pipe.process(image_path, audio_path, output_path, 
             min_resolution=512, inference_steps=25, 
             dynamic_scale=args.dynamic_scale)
```

| Parameter | Description |
|-----------|-------------|
| `min_resolution` | Minimum resolution of the generated video (default: 512) |
| `inference_steps` | Number of diffusion steps (more steps = higher quality but slower generation) |
| `dynamic_scale` | Controls the intensity of facial movements in response to audio |

Sources: [demo.py:26]()

## Web Interfaces

In addition to the command line interface, Sonic can be accessed through web-based interfaces.

### Hugging Face Spaces Demo

Sonic is available as a zero-GPU demo on Hugging Face, allowing you to try the system without installing it locally:

1. Visit [https://huggingface.co/spaces/xiaozhongji/Sonic](https://huggingface.co/spaces/xiaozhongji/Sonic)
2. Upload your portrait image
3. Upload or record your audio file
4. Adjust generation parameters as needed
5. Click "Generate" and wait for the animation to complete

For processing longer videos or higher resolutions, consider using the official demo or running locally.

Sources: [README.md:10-12](), [README.md:31-32]()

### Official Online Demo

The official Sonic demo offers potentially better performance:

1. Visit [http://demo.sonic.jixiaozhong.online/](http://demo.sonic.jixiaozhong.online/)
2. Follow similar steps as the Hugging Face demo

Sources: [README.md:35-36]()

```mermaid
flowchart LR
    subgraph "User Interfaces"
        cli["Command Line Interface
        demo.py"]
        hf["Hugging Face Spaces
        xiaozhongji/Sonic"]
        demo["Official Online Demo
        demo.sonic.jixiaozhong.online"]
    end
    
    subgraph "Core Engine"
        sonic["Sonic Class
        Portrait Animation Pipeline"]
    end
    
    cli --> sonic
    hf --> sonic
    demo --> sonic
```

Sources: [README.md:6-12](), [README.md:35-36]()

## ComfyUI Integration

For users who prefer a node-based workflow, Sonic has been integrated into ComfyUI by community contributors.

### Setting Up ComfyUI Sonic

1. Install [ComfyUI](https://github.com/comfyanonymous/ComfyUI)
2. Install the [ComfyUI_Sonic](https://github.com/smthemex/ComfyUI_Sonic) extension
3. Configure the extension with your Sonic model weights

### Using Sonic in ComfyUI

In ComfyUI, Sonic can be used as part of a larger image or video processing workflow, allowing for more creative control and combination with other models and effects.

Sources: [README.md:27](), [README.md:50]()

## Best Practices

### Input Image Selection

For optimal results:

- Choose images with clear, well-lit faces
- Portraits with neutral expressions work best
- Higher resolution images (at least 512×512 pixels) produce better animations
- Images with a single face are recommended (though multiple faces can be detected)

### Audio Preparation

- Use clear audio with minimal background noise
- Speech audio works best, though singing can produce interesting results
- Audio length affects generation time; start with shorter clips (5-15 seconds)
- For multiple languages, Whisper handles transcription

### Parameter Tuning

- Start with default parameters and adjust as needed
- For subtle animations, reduce the `dynamic_scale` value
- For higher quality (but slower) generation, increase `inference_steps`
- If face detection is inaccurate, try manual cropping before input

## Troubleshooting

### Face Detection Issues

If Sonic fails to detect a face or detects it incorrectly:
- Ensure the face is clearly visible and well-lit
- Try a different image
- Pre-crop the image manually to focus on the face

The system will output face detection information including:
```
{'face_num': 1, 'crop_bbox': [x1, y1, x2, y2]}
```

If `face_num` is -1, no face was detected.

### Generation Quality Issues

If the animation quality is poor:
- Try increasing the `inference_steps` parameter
- Ensure your input image has sufficient resolution
- Adjust the `dynamic_scale` parameter to control animation intensity

### Resource Limitations

Sonic requires significant GPU resources:
- The model is tested on a single 32GB GPU
- Generation time varies based on video length and resolution
- For large or high-resolution outputs, ensure adequate GPU memory is available

Sources: [README.md:57-60]()

## Usage Restrictions

Sonic is released under a **non-commercial license** (CC BY-NC-SA 4.0). For commercial applications, Tencent Cloud offers a Video Creation Large Model API based on similar technology.

Sources: [README.md:13-15](), [README.md:29]()

---

