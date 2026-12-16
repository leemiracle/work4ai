<!-- source: DeepWiki mcp.deepwiki.com · repo magic-research/magic-animate · page 3 Usage · fetched 2026-11-19 -->

# Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [demo/gradio_animate.py](demo/gradio_animate.py)
- [demo/gradio_animate_dist.py](demo/gradio_animate_dist.py)

</details>



This page explains how to use MagicAnimate to create temporally consistent human image animations. MagicAnimate provides two main interfaces for generating animations: a web-based Gradio interface and a command-line interface (CLI). Both interfaces support single-GPU and multi-GPU execution modes to accommodate different hardware configurations.

For installation instructions, see [Installation](#2).

## Usage Overview

```mermaid
flowchart TD
    subgraph "Usage Options"
        WebInterface["Web Interface (Gradio)"]
        CommandLine["Command Line Interface"]
    end
    
    subgraph "Hardware Configurations"
        SingleGPU["Single GPU Mode"]
        MultiGPU["Multi-GPU Mode"]
    end
    
    subgraph "Inputs"
        SourceImage["Source Image"]
        MotionSequence["Motion Sequence (DensePose)"]
        Parameters["Animation Parameters"]
    end
    
    subgraph "Output"
        Animation["Generated Animation"]
    end
    
    WebInterface --> SingleGPU & MultiGPU
    CommandLine --> SingleGPU & MultiGPU
    
    SourceImage --> Animation
    MotionSequence --> Animation
    Parameters --> Animation
    
    SingleGPU --> Animation
    MultiGPU --> Animation
```

Sources: [README.md:95-119](), [demo/gradio_animate.py:11-38](), [demo/gradio_animate_dist.py:11-38]()

## Common Parameters

Both interfaces use the same set of core parameters to control the animation process:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| Reference Image | Source image to be animated | N/A |
| Motion Sequence | DensePose video that provides the motion | N/A |
| Random Seed | Controls randomness for reproducibility | 1 |
| Sampling Steps | Number of diffusion steps | 25 |
| Guidance Scale | Controls adherence to the motion | 7.5 |

Sources: [demo/gradio_animate.py:45-52](), [demo/gradio_animate_dist.py:60-67]()

## Web Interface

The web interface provides an intuitive way to interact with MagicAnimate through a browser. It's built using Gradio and offers immediate visual feedback.

```mermaid
flowchart LR
    subgraph "Gradio Web Interface"
        UploadImage["Upload Reference Image"]
        UploadVideo["Upload Motion Sequence"]
        SetParams["Set Parameters"]
        ClickAnimate["Click Animate Button"]
        ViewResult["View Animation Result"]
    end
    
    UploadImage --> SetParams
    UploadVideo --> SetParams
    SetParams --> ClickAnimate
    ClickAnimate --> ViewResult
```

Sources: [demo/gradio_animate.py:24-79](), [demo/gradio_animate_dist.py:39-101]()

### Single-GPU Mode

For systems with a single GPU, you can launch the Gradio interface with:

```bash
python3 -m demo.gradio_animate
```

This will start a web server that you can access through your browser.

Sources: [README.md:112-114]()

### Multi-GPU Mode

For systems with multiple GPUs, use the distributed version:

```bash
python3 -m demo.gradio_animate_dist
```

The multi-GPU mode distributes the workload across available GPUs, significantly improving processing speed for complex animations.

Sources: [README.md:116-118]()

## Command Line Interface

The command line interface is ideal for batch processing or integration into automated workflows.

```mermaid
flowchart TD
    subgraph "Command Line Flow"
        PrepareInputs["Prepare Input Files"]
        RunScript["Run Animation Script"]
        CheckOutput["Check Output Directory"]
    end
    
    PrepareInputs --> RunScript
    RunScript --> CheckOutput
    
    subgraph "Scripts"
        SingleGPUScript["animate.sh"]
        MultiGPUScript["animate_dist.sh"]
    end
    
    RunScript --> SingleGPUScript
    RunScript --> MultiGPUScript
```

Sources: [README.md:96-104]()

### Single-GPU Mode

To run MagicAnimate on a single GPU from the command line:

```bash
bash scripts/animate.sh
```

This script processes the animation using a single GPU.

Sources: [README.md:97-100]()

### Multi-GPU Mode

For distributed processing across multiple GPUs:

```bash
bash scripts/animate_dist.sh
```

This distributes the workload, making it faster to generate animations with high-quality settings.

Sources: [README.md:101-104]()

## Parameter Flow

The following diagram illustrates how the input parameters affect the animation generation process:

```mermaid
flowchart TD
    subgraph "User Input Parameters"
        SourceImage["Reference Image"]
        MotionVideo["Motion Sequence"]
        Seed["Random Seed"]
        Steps["Sampling Steps"]
        GuidanceScale["Guidance Scale"]
    end
    
    subgraph "Animation Pipeline"
        AppearanceEncoder["Appearance Encoder"]
        DensePoseControl["DensePose ControlNet"]
        DiffusionModel["Diffusion Model"]
        TemporalAttention["Temporal Attention Module"]
    end
    
    SourceImage --> AppearanceEncoder
    MotionVideo --> DensePoseControl
    Seed --> DiffusionModel
    Steps --> DiffusionModel
    GuidanceScale --> DiffusionModel
    
    AppearanceEncoder --> DiffusionModel
    DensePoseControl --> DiffusionModel
    TemporalAttention --> DiffusionModel
    
    DiffusionModel --> AnimationResult["Animation Result"]
```

Sources: [demo/gradio_animate.py:21-22](), [demo/gradio_animate_dist.py:23-37]()

## Examples

MagicAnimate comes with several built-in examples that demonstrate its capabilities:

1. Mona Lisa animation with running motion
2. Portrait animation with custom motion
3. DALL-E generated image animations
4. Multi-person animation

To use these examples in the Gradio interface, simply click on one of the example cards displayed at the bottom of the page.

Sources: [demo/gradio_animate.py:82-93](), [demo/gradio_animate_dist.py:103-115]()

## Tips for Best Results

- For reference images, use clear, front-facing portraits with good lighting
- Ensure the motion sequence video has clean DensePose tracking
- Experiment with different guidance scale values:
  - Lower values (4-6): More creative but potentially less accurate animations
  - Higher values (7-9): Closer adherence to the motion sequence
- For complex animations, consider using the multi-GPU mode for faster processing
- If results are inconsistent, try a different random seed value

Sources: [demo/gradio_animate.py:45-52](), [demo/gradio_animate_dist.py:60-67]()

---

