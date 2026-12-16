<!-- source: DeepWiki mcp.deepwiki.com · repo antgroup/echomimic · page 5 Configuration · fetched 2026-11-19 -->

# Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [configs/prompts/animation_acc.yaml](configs/prompts/animation_acc.yaml)
- [configs/prompts/animation_pose_acc.yaml](configs/prompts/animation_pose_acc.yaml)
- [src/utils/step_func.py](src/utils/step_func.py)

</details>



This page documents the configuration system in EchoMimic, which controls how the various audio-driven portrait animation pipelines function. EchoMimic uses YAML configuration files to specify model paths, inference parameters, and test cases. For information about the different pipelines available in EchoMimic, see [Pipelines](#3).

## Configuration Files Overview

EchoMimic uses a hierarchical configuration system with YAML files organized in the `configs/` directory. The configuration files control all aspects of the system, from model loading to inference parameters and test case definitions.

```mermaid
flowchart TD
    subgraph "Configuration System"
        direction TB
        ConfigFiles["Configuration Files"] --> PromptConfigs["Prompt Configs"]
        ConfigFiles --> InferenceConfigs["Inference Configs"]
        
        subgraph "Prompt Configs"
            direction TB
            Animation["animation.yaml"]
            AnimationPose["animation_pose.yaml"]
            AnimationAcc["animation_acc.yaml"]
            AnimationPoseAcc["animation_pose_acc.yaml"]
        end
        
        subgraph "Inference Configs"
            InferenceV2["inference_v2.yaml"]
        end
    end
    
    PromptConfigs --> |loads| Models["Model Paths"]
    PromptConfigs --> |defines| TestCases["Test Cases"]
    PromptConfigs --> |references| InferenceConfigs
    
    Models --> |used by| Pipeline["Pipeline Initialization"]
    TestCases --> |used by| Inference["Inference Process"]
    InferenceConfigs --> |configures| InferenceParams["Inference Parameters"]
```

Sources: [configs/prompts/animation_acc.yaml](), [configs/prompts/animation_pose_acc.yaml]()

## Configuration File Types

EchoMimic provides different configuration files for different pipeline variants:

| Configuration File | Purpose |
|-------------------|---------|
| `animation.yaml` | Standard audio-to-video pipeline |
| `animation_pose.yaml` | Audio-to-video with pose control |
| `animation_acc.yaml` | Accelerated audio-to-video pipeline |
| `animation_pose_acc.yaml` | Accelerated audio-to-video with pose control |

Sources: [configs/prompts/animation_acc.yaml](), [configs/prompts/animation_pose_acc.yaml](), [README.md:205-242]()

## Configuration Structure

Each configuration file follows a consistent structure with several key sections. The following diagram illustrates the structure of a typical configuration file:

```mermaid
classDiagram
    class ConfigFile {
        dependency_models
        echo_mimic_checkpoint
        denoising_model_configs
        test_cases
    }
    
    class DependencyModels {
        pretrained_base_model_path
        pretrained_vae_path
        audio_model_path
    }
    
    class EchoMimicCheckpoint {
        denoising_unet_path
        reference_unet_path
        face_locator_path
        motion_module_path
    }
    
    class DenoisingModelConfigs {
        inference_config
        weight_dtype
    }
    
    class TestCases {
        image_path[]: audio_path[]
    }
    
    ConfigFile *-- DependencyModels
    ConfigFile *-- EchoMimicCheckpoint
    ConfigFile *-- DenoisingModelConfigs
    ConfigFile *-- TestCases
```

Sources: [configs/prompts/animation_acc.yaml:1-14](), [configs/prompts/animation_pose_acc.yaml:1-14]()

## Configuration Parameters

### Dependency Models

This section defines paths to external pretrained models that EchoMimic depends on:

| Parameter | Description | Default Value |
|-----------|-------------|--------------|
| `pretrained_base_model_path` | Path to the base diffusion model | `"./pretrained_weights/sd-image-variations-diffusers"` |
| `pretrained_vae_path` | Path to the VAE model | `"./pretrained_weights/sd-vae-ft-mse"` |
| `audio_model_path` | Path to the Whisper audio model | `"./pretrained_weights/audio_processor/whisper_tiny.pt"` |

Sources: [configs/prompts/animation_pose_acc.yaml:1-4](), [configs/prompts/animation_acc.yaml:1-4]()

### EchoMimic Checkpoints

This section defines paths to the core EchoMimic model components:

| Parameter | Description | Default Value (Standard) | Default Value (Accelerated) |
|-----------|-------------|-------------------------|----------------------------|
| `denoising_unet_path` | Path to the denoising UNet | `"./pretrained_weights/denoising_unet.pth"` | `"./pretrained_weights/denoising_unet_acc.pth"` |
| `reference_unet_path` | Path to the reference UNet | `"./pretrained_weights/reference_unet.pth"` | Same |
| `face_locator_path` | Path to the face locator model | `"./pretrained_weights/face_locator.pth"` | Same |
| `motion_module_path` | Path to the motion module | `"./pretrained_weights/motion_module.pth"` | `"./pretrained_weights/motion_module_acc.pth"` |

Different pipeline variants use different model variants, particularly for accelerated inference.

Sources: [configs/prompts/animation_pose_acc.yaml:6-10](), [configs/prompts/animation_acc.yaml:6-10]()

### Denoising Model Configs

This section defines inference parameters:

| Parameter | Description | Default Value |
|-----------|-------------|--------------|
| `inference_config` | Path to the inference configuration file | `"./configs/inference/inference_v2.yaml"` |
| `weight_dtype` | Data type for model weights during inference | `"fp16"` |

Sources: [configs/prompts/animation_pose_acc.yaml:12-14](), [configs/prompts/animation_acc.yaml:12-14]()

### Test Cases

This section defines the input images and audio files for testing:

```yaml
test_cases:
  "./assets/test_imgs/a.png":
    - "./assets/test_audios/echomimic_en.wav"
  "./assets/test_imgs/b.png":
    - "./assets/test_audios/echomimic_en_girl.wav"
```

For pose-controlled animation, pose data is also specified:

```yaml
test_cases:
  "./assets/test_pose_demo/d.jpg":
    - "./assets/test_pose_demo_audios/movie_0_clip_0.wav"
    - "./assets/test_pose_demo_pose"
```

Sources: [configs/prompts/animation_pose_acc.yaml:16-21](), [configs/prompts/animation_acc.yaml:16-27]()

## Configuration Flow in the System

The following diagram illustrates how configuration files are used in the EchoMimic system:

```mermaid
sequenceDiagram
    participant User
    participant Script as "Inference Script"
    participant Config as "Configuration File"
    participant Pipeline as "Pipeline"
    participant Components as "Model Components"
    
    User->>Script: Run inference script
    Script->>Config: Load configuration
    Config-->>Script: Configuration parameters
    
    Script->>Components: Load models using paths
    Components-->>Script: Loaded models
    
    Script->>Pipeline: Initialize with models
    Pipeline-->>Script: Pipeline instance
    
    Script->>Config: Get test cases
    Config-->>Script: Test cases
    
    loop For each test case
        Script->>Pipeline: Run inference
        Pipeline-->>Script: Generated video
        Script->>User: Save output video
    end
```

Sources: [README.md:202-242]()

## Configuration Usage for Different Pipelines

### Standard Audio-to-Video Pipeline

To use the standard audio-to-video pipeline, modify `animation.yaml` and run:

```bash
python -u infer_audio2vid.py
```

### Audio-Pose-Driven Pipeline 

To use the audio-pose-driven pipeline, modify `animation_pose.yaml` and run:

```bash
python -u infer_audio2vid_pose.py
```

### Accelerated Pipelines

For faster inference (approximately 10x speedup), use the accelerated configurations:

```bash
python -u infer_audio2vid_acc.py     # For audio-only
python -u infer_audio2vid_pose_acc.py # For audio+pose
```

Sources: [README.md:219-242]()

## Configuration Relationship with System Components

The following diagram shows how configuration parameters map to system components:

```mermaid
graph TD
    subgraph "Configuration Parameters"
        BaseModelPath["pretrained_base_model_path"]
        VAEPath["pretrained_vae_path"]
        AudioModelPath["audio_model_path"]
        DenoisingUNetPath["denoising_unet_path"]
        ReferenceUNetPath["reference_unet_path"]
        FaceLocatorPath["face_locator_path"]
        MotionModulePath["motion_module_path"]
        WeightDType["weight_dtype"]
    end
    
    subgraph "System Components"
        VAE["VAE"]
        RefUNet["ReferenceUNet"]
        DenoiseUNet["DenoisingUNet"]
        FaceLocator["FaceLocator"]
        AudioProc["AudioProcessor"]
        MotionModule["MotionModule"]
        Pipeline["Pipeline Class"]
    end
    
    BaseModelPath --> RefUNet
    BaseModelPath --> DenoiseUNet
    VAEPath --> VAE
    AudioModelPath --> AudioProc
    DenoisingUNetPath --> DenoiseUNet
    ReferenceUNetPath --> RefUNet
    FaceLocatorPath --> FaceLocator
    MotionModulePath --> MotionModule
    WeightDType --> |Affects all models| VAE
    WeightDType --> |Affects all models| RefUNet
    WeightDType --> |Affects all models| DenoiseUNet
    WeightDType --> |Affects all models| FaceLocator
    WeightDType --> |Affects all models| MotionModule
    
    VAE --> Pipeline
    RefUNet --> Pipeline
    DenoiseUNet --> Pipeline
    FaceLocator --> Pipeline
    AudioProc --> Pipeline
    MotionModule --> Pipeline
```

Sources: [configs/prompts/animation_acc.yaml](), [configs/prompts/animation_pose_acc.yaml]()

## Advanced Configuration

### Memory Optimization

The `weight_dtype` parameter controls memory usage:
- `fp16`: Uses half-precision floating point (reduces memory usage)
- `fp32`: Uses full-precision floating point (higher accuracy but more memory)

### Inference Parameters

The inference configuration file (`inference_v2.yaml`) contains additional parameters:

- Sampling steps
- Guidance scale
- Context frames and overlap
- DDIM scheduler parameters

### Step Function Configuration

EchoMimic uses special stepping functions for the diffusion process, defined in [src/utils/step_func.py:1-37](). These functions control how the denoising process works during inference.

Sources: [src/utils/step_func.py:1-37]()

## Creating Custom Configurations

To create a custom configuration for your own use case:

1. Copy one of the existing configuration files
2. Modify the model paths if you're using custom models
3. Update the test cases section with your input images and audio files
4. For pose-controlled animation, ensure you have the appropriate pose data

Example of a custom test case configuration:

```yaml
test_cases:
  "./path/to/your/reference_image.jpg":
    - "./path/to/your/audio_file.wav"
```

Sources: [README.md:212-216]()

## Configuration Best Practices

1. **Keep Default Model Paths**: Unless you have custom models, keep the default paths to pretrained models
2. **Use Accelerated Models**: For faster inference, use the accelerated pipeline configurations
3. **Memory Management**: If you encounter out-of-memory errors, ensure you're using `fp16` for `weight_dtype`
4. **Test Case Organization**: Organize your test cases logically, with one reference image per audio file
5. **File Path Consistency**: Ensure all file paths are correctly specified relative to the project root

Sources: [README.md:205-242](), [configs/prompts/animation_acc.yaml](), [configs/prompts/animation_pose_acc.yaml]()

---

