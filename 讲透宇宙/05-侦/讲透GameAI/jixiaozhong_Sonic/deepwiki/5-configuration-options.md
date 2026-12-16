<!-- source: DeepWiki mcp.deepwiki.com · repo jixiaozhong/Sonic · page 5 Configuration Options · fetched 2026-11-12 -->

# Configuration Options

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- config/inference/sonic.yaml

</details>



This document details the configurable parameters used in the Sonic audio-driven portrait animation system. These settings control model behavior, output quality, and generation characteristics during the animation process. For information about how to use these settings in practice, see [Usage Guide](#4).

## Overview of Configuration

Sonic uses a YAML-based configuration system with all parameters defined in a single file. The configuration options affect every aspect of the animation pipeline, from model loading to video generation parameters.

```mermaid
flowchart TD
    id1["Configuration File
    (sonic.yaml)"]
    
    subgraph "Model Paths"
        id2["Pretrained Model Path"]
        id3["UNet Checkpoint"]
        id4["Audio2Token Model"]
        id5["Audio2Bucket Model"]
    end
    
    subgraph "Video Parameters"
        id6["Frame Rate/Count"]
        id7["Resolution"]
        id8["Chunk Size"]
        id9["Interpolation"]
    end
    
    subgraph "Guidance Parameters"
        id10["Appearance Guidance"]
        id11["Audio Guidance"]
        id12["Noise Settings"]
    end
    
    subgraph "Processing"
        id13["Performance Settings"]
        id14["Random Seed"]
    end
    
    id1 --> id2
    id1 --> id3
    id1 --> id4
    id1 --> id5
    id1 --> id6
    id1 --> id7
    id1 --> id8
    id1 --> id9
    id1 --> id10
    id1 --> id11
    id1 --> id12
    id1 --> id13
    id1 --> id14
```

Sources: [config/inference/sonic.yaml:1-29]()

## Configuration File Structure

The main configuration file for Sonic is located at `config/inference/sonic.yaml`. This file contains all parameters needed for the animation pipeline, organized logically by their function.

### Default Configuration Parameters

Below is a table of all available configuration parameters with their default values:

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| `pretrained_model_name_or_path` | "checkpoints/stable-video-diffusion-img2vid-xt" | Path to the Stable Video Diffusion model |
| `unet_checkpoint_path` | "checkpoints/Sonic/unet.pth" | Path to the UNet model for frame generation |
| `audio2token_checkpoint_path` | "checkpoints/Sonic/audio2token.pth" | Path to the audio tokenization model |
| `audio2bucket_checkpoint_path` | "checkpoints/Sonic/audio2bucket.pth" | Path to the audio bucketing model |
| `weight_dtype` | "fp16" | Computation precision (fp16 or fp32) |
| `num_inference_steps` | 25 | Number of diffusion steps for generation |
| `n_sample_frames` | 25 | Number of frames to generate per chunk |
| `fps` | 12.5 | Frames per second in output video |
| `decode_chunk_size` | 8 | Number of frames to process at once |
| `motion_bucket_scale` | 1.0 | Controls motion intensity |
| `image_size` | 512 | Output frame resolution (square) |
| `area` | 1.1 | Face detection area multiplier |
| `frame_num` | 10000 | Maximum number of frames to generate |
| `step` | 2 | Frame step size for processing |
| `overlap` | 0 | Frame overlap between chunks |
| `shift_offset` | 7 | Audio-visual alignment offset |
| `min_appearance_guidance_scale` | 2.0 | Minimum appearance guidance strength |
| `max_appearance_guidance_scale` | 2.0 | Maximum appearance guidance strength |
| `audio_guidance_scale` | 7.5 | Strength of audio influence on animation |
| `i2i_noise_strength` | 1.0 | Image-to-image noise level |
| `ip_audio_scale` | 1.0 | Audio influence scaling factor |
| `noise_aug_strength` | 0.00 | Noise augmentation strength |
| `use_interframe` | True | Enable frame interpolation |
| `seed` | 72589 | Random seed for generation |

Sources: [config/inference/sonic.yaml:1-29]()

## Guidance Parameters

Guidance parameters control how closely the generated animation follows the input image appearance and input audio characteristics. These parameters significantly affect the quality and behavior of the generated animation.

```mermaid
graph TD
    id1["Guidance Parameters"]
    id2["Appearance Guidance"]
    id3["Audio Guidance"]
    id4["Noise Settings"]
    
    id1 --> id2
    id1 --> id3
    id1 --> id4
    
    id2 --> id5["min_appearance_guidance_scale: 2.0"]
    id2 --> id6["max_appearance_guidance_scale: 2.0"]
    
    id3 --> id7["audio_guidance_scale: 7.5"]
    id3 --> id8["ip_audio_scale: 1.0"]
    
    id4 --> id9["i2i_noise_strength: 1.0"]
    id4 --> id10["noise_aug_strength: 0.00"]
```

### Appearance Guidance Parameters

- **`min_appearance_guidance_scale`** (Default: 2.0): Minimum strength of guidance to maintain facial appearance similarity to the original portrait. Higher values produce animations that more closely resemble the input image.

- **`max_appearance_guidance_scale`** (Default: 2.0): Maximum strength of appearance guidance. When identical to the minimum value, a consistent guidance is applied. When different, the guidance varies dynamically.

### Audio Guidance Parameters

- **`audio_guidance_scale`** (Default: 7.5): Controls how strongly the audio features influence the generated animation. Higher values create more pronounced movements in response to audio, while lower values result in subtler animations.

- **`ip_audio_scale`** (Default: 1.0): Scaling factor for audio influence processing. Adjusts the overall impact of audio on the animation pipeline.

### Noise Parameters

- **`i2i_noise_strength`** (Default: 1.0): Controls the noise strength in image-to-image transitions. Higher values allow for more variation between frames but may reduce temporal consistency.

- **`noise_aug_strength`** (Default: 0.00): Strength of noise augmentation applied during the generation process. Can add variation but may reduce quality if set too high.

Sources: [config/inference/sonic.yaml:19-24]()

## Video Parameters

Video parameters control the technical aspects of the generated animation, including frame rate, resolution, and processing details.

```mermaid
graph TD
    id1["Video Parameters"]
    
    id2["Frame Settings"]
    id3["Processing Settings"]
    id4["Quality Settings"]
    
    id1 --> id2
    id1 --> id3
    id1 --> id4
    
    id2 --> id5["n_sample_frames: 25"]
    id2 --> id6["fps: 12.5"]
    id2 --> id7["frame_num: 10000"]
    
    id3 --> id8["decode_chunk_size: 8"]
    id3 --> id9["step: 2"]
    id3 --> id10["overlap: 0"]
    id3 --> id11["shift_offset: 7"]
    
    id4 --> id12["image_size: 512"]
    id4 --> id13["use_interframe: True"]
    id4 --> id14["motion_bucket_scale: 1.0"]
```

### Frame Settings

- **`n_sample_frames`** (Default: 25): Number of frames to generate per processing chunk.

- **`fps`** (Default: 12.5): Frames per second in the output video. Affects both the animation speed and the perceived smoothness.

- **`frame_num`** (Default: 10000): Maximum number of frames to generate. Sets an upper limit for very long audio inputs.

### Processing Settings

- **`decode_chunk_size`** (Default: 8): Number of frames to process simultaneously during generation. Smaller values use less memory but may process slower.

- **`step`** (Default: 2): Step size between processed frames. Higher values skip frames during processing (useful for optimization).

- **`overlap`** (Default: 0): Number of frames to overlap between processing chunks. Higher values can improve coherence between chunks.

- **`shift_offset`** (Default: 7): Offset value for audio-visual alignment, measured in frames. Adjusts for synchronization between lip movements and audio.

### Quality Settings

- **`image_size`** (Default: 512): Resolution of output frames in pixels (square format). Higher values produce more detailed outputs but require more computation.

- **`use_interframe`** (Default: True): Enables frame interpolation using the RIFE algorithm. Produces smoother animation by generating intermediate frames.

- **`motion_bucket_scale`** (Default: 1.0): Controls the intensity of motion in the animation. Higher values create more pronounced movements.

- **`area`** (Default: 1.1): Multiplier for the face detection area. Values greater than 1.0 expand the detected face region.

Sources: [config/inference/sonic.yaml:8-17](), [config/inference/sonic.yaml:26-26]()

## Model Path Configuration

These parameters specify the locations of the required model checkpoints for Sonic to function properly.

```mermaid
graph TD
    id1["Model Path Parameters"]
    
    id2["pretrained_model_name_or_path:
    checkpoints/stable-video-diffusion-img2vid-xt"]
    
    id3["unet_checkpoint_path:
    checkpoints/Sonic/unet.pth"]
    
    id4["audio2token_checkpoint_path:
    checkpoints/Sonic/audio2token.pth"]
    
    id5["audio2bucket_checkpoint_path:
    checkpoints/Sonic/audio2bucket.pth"]
    
    id1 --> id2
    id1 --> id3
    id1 --> id4
    id1 --> id5
    
    id2 --> id6["Stable Video Diffusion Model"]
    id3 --> id7["UNet Frame Generator"]
    id4 --> id8["Audio to Token Converter"]
    id5 --> id9["Audio to Bucket Converter"]
```

- **`pretrained_model_name_or_path`** (Default: "checkpoints/stable-video-diffusion-img2vid-xt"): Path to the Stable Video Diffusion model used for enhancing generated frames into a coherent video.

- **`unet_checkpoint_path`** (Default: "checkpoints/Sonic/unet.pth"): Path to the UNet model responsible for generating individual frames based on audio and image inputs.

- **`audio2token_checkpoint_path`** (Default: "checkpoints/Sonic/audio2token.pth"): Path to the model that converts audio features into tokens used by the frame generation process.

- **`audio2bucket_checkpoint_path`** (Default: "checkpoints/Sonic/audio2bucket.pth"): Path to the model that transforms audio into bucket embeddings for animation guidance.

Sources: [config/inference/sonic.yaml:1-4]()

## Technical Parameters

These parameters control technical aspects of the generation process, including performance and reproducibility settings.

### Performance Settings

- **`weight_dtype`** (Default: "fp16"): Computation precision used during inference. Options:
  - `fp16`: Half-precision (16-bit) floating-point. Faster, requires less memory, but slightly lower precision.
  - `fp32`: Single-precision (32-bit) floating-point. More precise but requires more memory and computational resources.

- **`num_inference_steps`** (Default: 25): Number of diffusion steps in the generation process. Higher values generally produce higher quality results but take longer to process.

### Reproducibility Settings

- **`seed`** (Default: 72589): Random seed for generation. Using the same seed with identical parameters will produce the same animation output, allowing for reproducible results.

Sources: [config/inference/sonic.yaml:6-8](), [config/inference/sonic.yaml:28-28]()

## Relationship Between Parameters and Animation Quality

The following diagram illustrates how different parameter groups affect the quality and characteristics of the generated animation:

```mermaid
flowchart TD
    id1["Input Portrait"]
    id2["Input Audio"]
    
    subgraph "Configuration Parameters"
        id3["Appearance Guidance
        min_appearance_guidance_scale
        max_appearance_guidance_scale"]
        
        id4["Audio Guidance
        audio_guidance_scale
        ip_audio_scale"]
        
        id5["Video Parameters
        fps
        image_size
        motion_bucket_scale"]
        
        id6["Processing Parameters
        num_inference_steps
        decode_chunk_size
        use_interframe"]
    end
    
    id7["Animation Pipeline"]
    
    subgraph "Output Quality Factors"
        id8["Facial Resemblance"]
        id9["Lip Sync Accuracy"]
        id10["Motion Smoothness"]
        id11["Visual Fidelity"]
    end
    
    id1 --> id7
    id2 --> id7
    
    id3 --> id7
    id4 --> id7
    id5 --> id7
    id6 --> id7
    
    id7 --> id12["Generated Animation"]
    
    id3 --> id8
    id4 --> id9
    id5 --> id10
    id6 --> id11
    
    id8 --> id12
    id9 --> id12
    id10 --> id12
    id11 --> id12
```

Sources: [config/inference/sonic.yaml:1-29]()

## Tips for Configuration Adjustment

Here are some practical tips for adjusting configuration parameters to achieve desired results:

1. **For Improved Lip Sync**:
   - Increase `audio_guidance_scale` (try 8-10)
   - Adjust `shift_offset` if audio and video seem misaligned

2. **For Better Portrait Resemblance**:
   - Increase `min_appearance_guidance_scale` and `max_appearance_guidance_scale` (try 2.5-3.0)
   - Reduce `i2i_noise_strength` slightly

3. **For Smoother Motion**:
   - Ensure `use_interframe` is set to `True`
   - Increase `fps` to 15-20
   - Reduce `motion_bucket_scale` slightly

4. **For Higher Quality Output**:
   - Increase `num_inference_steps` to 30-40
   - Set `weight_dtype` to "fp32" if hardware permits
   - Increase `image_size` to 576 or 640

5. **For Faster Processing**:
   - Reduce `num_inference_steps` to 15-20
   - Keep `weight_dtype` at "fp16"
   - Increase `decode_chunk_size` if memory allows

Sources: [config/inference/sonic.yaml:1-29]()

## Configuration File Example

Below is the complete default configuration file for reference:

```yaml
pretrained_model_name_or_path: "checkpoints/stable-video-diffusion-img2vid-xt"
unet_checkpoint_path: "checkpoints/Sonic/unet.pth"
audio2token_checkpoint_path: "checkpoints/Sonic/audio2token.pth"
audio2bucket_checkpoint_path: "checkpoints/Sonic/audio2bucket.pth"

weight_dtype: 'fp16'  # [fp16, fp32]

num_inference_steps: 25
n_sample_frames: 25
fps: 12.5
decode_chunk_size: 8
motion_bucket_scale: 1.0
image_size: 512
area: 1.1
frame_num: 10000
step: 2
overlap: 0
shift_offset: 7
min_appearance_guidance_scale: 2.0
max_appearance_guidance_scale: 2.0
audio_guidance_scale: 7.5
i2i_noise_strength: 1.0
ip_audio_scale: 1.0
noise_aug_strength: 0.00

use_interframe: True

seed: 72589
```

Sources: [config/inference/sonic.yaml:1-29]()

---

