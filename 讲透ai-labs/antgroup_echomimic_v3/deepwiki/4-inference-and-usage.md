<!-- source: DeepWiki mcp.deepwiki.com · repo antgroup/echomimic_v3 · page 4 Inference and Usage · fetched 2026-11-19 -->

# Inference and Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [infer.py](infer.py)

</details>



This page provides a comprehensive guide for running inference with EchoMimicV3 to generate human animations from multi-modal inputs. For detailed information about the underlying system architecture, see [System Architecture](#3). For in-depth configuration parameter explanations, see [Configuration Options](#4.1). For information about the demo datasets used in examples, see [Demo Datasets](#4.2).

## Overview

The inference process in EchoMimicV3 transforms multi-modal inputs (text prompts, audio files, reference images, and face masks) into synchronized human animation videos. The main entry point is the `infer.py` script, which orchestrates model loading, data preprocessing, and video generation through the `WanFunInpaintAudioPipeline`.

## Inference Pipeline Architecture

The following diagram shows how the main inference components interact in code:

```mermaid
graph TD
    subgraph "infer.py Main Script"
        Config["Config()"]
        main["main()"]
        load_wav2vec["load_wav2vec_models()"]
        extract_audio["extract_audio_features()"]
        get_sample_size_func["get_sample_size()"]
        get_ip_mask_func["get_ip_mask()"]
    end
    
    subgraph "Model Components"
        WanTransformerAudioMask3DModel["WanTransformerAudioMask3DModel"]
        AutoencoderKLWan["AutoencoderKLWan"] 
        WanT5EncoderModel["WanT5EncoderModel"]
        CLIPModel["CLIPModel"]
        Wav2Vec2Model["Wav2Vec2Model"]
    end
    
    subgraph "Pipeline System"
        WanFunInpaintAudioPipeline["WanFunInpaintAudioPipeline"]
        scheduler_cls["FlowDPMSolverMultistepScheduler"]
    end
    
    subgraph "Input Processing"
        get_image_to_video_latent3["get_image_to_video_latent3()"]
        get_teacache_coefficients["get_teacache_coefficients()"]
        save_videos_grid["save_videos_grid()"]
    end
    
    Config --> main
    main --> load_wav2vec
    main --> WanTransformerAudioMask3DModel
    main --> AutoencoderKLWan
    main --> WanT5EncoderModel
    main --> CLIPModel
    
    WanTransformerAudioMask3DModel --> WanFunInpaintAudioPipeline
    AutoencoderKLWan --> WanFunInpaintAudioPipeline
    WanT5EncoderModel --> WanFunInpaintAudioPipeline
    CLIPModel --> WanFunInpaintAudioPipeline
    scheduler_cls --> WanFunInpaintAudioPipeline
    
    load_wav2vec --> Wav2Vec2Model
    main --> extract_audio
    main --> get_sample_size_func
    main --> get_ip_mask_func
    main --> get_image_to_video_latent3
    main --> save_videos_grid
    
    WanFunInpaintAudioPipeline --> save_videos_grid
```

Sources: [infer.py:1-388]()

## Basic Usage

### Quick Start Command

The simplest way to run inference is using the default configuration:

```bash
python infer.py
```

This command uses the predefined test cases in the `Config` class and generates animations using the default parameters.

### Input Data Structure

EchoMimicV3 expects inputs organized in a specific directory structure:

```
datasets/echomimicv3_demos/
├── imgs/           # Reference images (.png, .jpeg, .jpg)
├── audios/         # Audio files (.WAV, .wav)  
├── masks/          # Face mask coordinates (.npy)
└── prompts/        # Text prompts (.txt)
```

Sources: [infer.py:93-98](), [infer.py:237-241]()

## Multi-Modal Input Processing Flow

The following diagram illustrates how different input types are processed through specific code functions:

```mermaid
graph LR
    subgraph "Input Files"
        ref_img_path["ref_img_path<br/>(PNG/JPEG/JPG)"]
        audio_path["audio_path<br/>(WAV file)"]
        ip_mask_path["ip_mask_path<br/>(NPY file)"]
        prompt_path["prompt_path<br/>(TXT file)"]
    end
    
    subgraph "Processing Functions"
        Image_open["Image.open().convert('RGB')"]
        extract_audio_features_func["extract_audio_features()"]
        np_load["np.load()"]
        file_read["f.read()"]
    end
    
    subgraph "Feature Extraction"
        Wav2Vec2Processor["Wav2Vec2Processor"]
        Wav2Vec2Model_process["Wav2Vec2Model"]
        get_mask_coord_func["get_mask_coord()"]
        get_ip_mask_process["get_ip_mask()"]
    end
    
    subgraph "Pipeline Input"
        ref_img["ref_img"]
        audio_embeds["audio_embeds"]
        ip_mask["ip_mask"]
        prompt["prompt"]
        clip_image["clip_image"]
    end
    
    ref_img_path --> Image_open
    audio_path --> extract_audio_features_func
    ip_mask_path --> np_load
    prompt_path --> file_read
    
    Image_open --> ref_img
    extract_audio_features_func --> Wav2Vec2Processor
    extract_audio_features_func --> Wav2Vec2Model_process
    np_load --> get_ip_mask_process
    file_read --> prompt
    
    Wav2Vec2Processor --> audio_embeds
    Wav2Vec2Model_process --> audio_embeds
    get_ip_mask_process --> ip_mask
    
    ref_img --> get_image_to_video_latent3_func["get_image_to_video_latent3()"]
    get_image_to_video_latent3_func --> clip_image
```

Sources: [infer.py:111-118](), [infer.py:137-143](), [infer.py:237-261](), [infer.py:292-293]()

## Key Configuration Parameters

The `Config` class in `infer.py` defines all inference parameters. Here are the most important ones:

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| `guidance_scale` | 4.5 | Text CFG scale (4.0-6.0 optimal range) |
| `audio_guidance_scale` | 2.5 | Audio CFG scale (2.0-3.0 optimal range) |
| `num_inference_steps` | 20 | Sampling steps (5 for talking head, 15-25 for talking body) |
| `teacache_threshold` | 0.1 | TeaCache optimization threshold (0-0.1 range) |
| `partial_video_length` | 113 | Maximum frames per generation chunk |
| `overlap_video_length` | 8 | Frame overlap between chunks |
| `sample_size` | [768, 768] | Output video resolution |
| `fps` | 25 | Output video frame rate |

Sources: [infer.py:44-99]()

## Video Generation Process

### Chunked Processing

EchoMimicV3 processes long videos in chunks to manage memory usage. The generation loop handles this automatically:

```mermaid
graph TD
    subgraph "Video Length Calculation"
        audio_clip["AudioFileClip(audio_path)"]
        duration["audio_clip.duration"]
        video_length["video_length = duration * fps"]
    end
    
    subgraph "Chunk Processing Loop"
        init_frames["init_frames = 0"]
        while_loop["while init_frames < video_length"]
        partial_video_length_calc["partial_video_length = min(113, remaining)"]
        get_image_to_video_latent3_call["get_image_to_video_latent3()"]
        pipeline_call["pipeline()"]
    end
    
    subgraph "Overlap Blending"
        mix_ratio["mix_ratio calculation"]
        blend_frames["blend overlapping frames"]
        torch_cat["torch.cat() concatenation"]
    end
    
    subgraph "Output Generation"
        save_videos_grid_call["save_videos_grid()"]
        VideoFileClip_create["VideoFileClip()"]
        with_audio["video.with_audio()"]
        write_videofile["write_videofile()"]
    end
    
    audio_clip --> duration
    duration --> video_length
    video_length --> while_loop
    
    while_loop --> partial_video_length_calc
    partial_video_length_calc --> get_image_to_video_latent3_call
    get_image_to_video_latent3_call --> pipeline_call
    
    pipeline_call --> mix_ratio
    mix_ratio --> blend_frames
    blend_frames --> torch_cat
    
    torch_cat --> while_loop
    while_loop --> save_videos_grid_call
    save_videos_grid_call --> VideoFileClip_create
    VideoFileClip_create --> with_audio
    with_audio --> write_videofile
```

Sources: [infer.py:268-274](), [infer.py:295-368](), [infer.py:369-383]()

## Advanced Features

### TeaCache Optimization

TeaCache can be enabled for performance optimization:

```python
if config.enable_teacache:
    coefficients = get_teacache_coefficients(config.model_name)
    pipeline.transformer.enable_teacache(
        coefficients, config.num_inference_steps, config.teacache_threshold,
        num_skip_start_steps=config.num_skip_start_steps, 
        offload=config.teacache_offload
    )
```

Sources: [infer.py:219-225]()

### Dynamic CFG Scaling

The system supports dynamic classifier-free guidance scaling for both text and audio:

- `use_dynamic_cfg`: Dynamically adjusts text guidance during generation
- `use_dynamic_acfg`: Dynamically adjusts audio guidance during generation

Sources: [infer.py:81-82](), [infer.py:332-333]()

### Scheduler Options

Three scheduler types are available:

| Scheduler | Class Name | Use Case |
|-----------|------------|----------|
| `Flow` | `FlowMatchEulerDiscreteScheduler` | Basic flow matching |
| `Flow_Unipc` | `FlowUniPCMultistepScheduler` | UniPC solver |
| `Flow_DPM++` | `FlowDPMSolverMultistepScheduler` | DPM++ solver (default) |

Sources: [infer.py:201-206]()

## Best Practices

### Parameter Recommendations

Based on the README guidance:

- **Audio CFG**: Use 2-3 for optimal lip synchronization. Higher values improve sync but may reduce visual quality.
- **Text CFG**: Use 4-6 for optimal prompt following. Higher values improve prompt adherence but may reduce visual quality.
- **TeaCache**: Keep threshold between 0-0.1 for performance gains without quality loss.
- **Sampling Steps**: Use 5 steps for talking head animations, 15-25 steps for talking body animations.
- **Long Videos**: Enable Long Video CFG for videos longer than 138 frames.

Sources: [README.md:113-118]()

### Memory Management

The system includes several memory optimization features:

- Chunked video processing with configurable `partial_video_length`
- Frame overlap blending to ensure smooth transitions
- TeaCache offloading option for reduced memory usage
- Weight data type configuration (`torch.bfloat16` default)

Sources: [infer.py:67](), [infer.py:75-76](), [infer.py:88]()

### File Organization Tips

Organize your input data to match the expected directory structure. The system supports multiple image formats (PNG, JPEG, JPG) and will automatically search for the correct extension. Audio files should be in WAV format at 16kHz sampling rate for optimal results.

Sources: [infer.py:145-151](), [infer.py:112-114]()

---

