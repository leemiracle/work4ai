<!-- source: DeepWiki mcp.deepwiki.com · repo riffusion/riffusion-hobby · extra page Audio to Audio Transformation · fetched 2026-12-09 -->

# Audio to Audio Transformation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [riffusion/streamlit/tasks/audio_to_audio.py](riffusion/streamlit/tasks/audio_to_audio.py)
- [riffusion/streamlit/util.py](riffusion/streamlit/util.py)

</details>



This page documents the Audio to Audio transformation feature in Riffusion, which allows users to modify existing audio using text prompts. The system processes uploaded audio through a spectrogram-based diffusion model to transform its characteristics while preserving its overall structure. For information about generating audio from text without an initial audio input, see [Text to Audio Generation](#3.2.1).

## Overview

Audio to Audio transformation enables users to:
- Transform existing audio with text prompts
- Interpolate between two different prompts across the duration of the audio
- Process audio files of arbitrary length
- Control the strength of the transformation

```mermaid
graph TD
    subgraph "Audio to Audio Transformation Flow"
        AudioFile["Source Audio File"] --> SplitAudio["Split Into Overlapping Clips"]
        SplitAudio --> ConvertToSpectrograms["Convert To Spectrogram Images"]
        ConvertToSpectrograms --> ModifySpectrograms["Modify With Text Prompt"]
        ModifySpectrograms --> ConvertToAudio["Convert Back To Audio"]
        ConvertToAudio --> StitchAudio["Stitch With Crossfade"]
        StitchAudio --> FinalAudio["Transformed Audio"]
    end
```

Sources: [riffusion/streamlit/tasks/audio_to_audio.py:17-331]()

## How It Works

The Audio to Audio transformation works by:

1. **Slicing the audio** into overlapping clips of configurable duration
2. **Converting each clip** to a spectrogram image
3. **Modifying the spectrogram** using the diffusion model guided by a text prompt
4. **Converting the modified spectrogram** back to audio
5. **Stitching the audio clips** together with crossfading to eliminate seams

```mermaid
sequenceDiagram
    participant User
    participant Interface as "Streamlit Interface"
    participant Converter as "SpectrogramImageConverter"
    participant Pipeline as "RiffusionPipeline"
    participant Util as "Audio Utilities"
    
    User->>Interface: Upload audio file
    User->>Interface: Enter text prompt(s)
    User->>Interface: Set parameters
    User->>Interface: Start transformation
    
    Interface->>Interface: Slice audio into clips
    
    loop For each clip
        Interface->>Converter: Convert to spectrogram
        Converter-->>Interface: Return spectrogram image
        
        Interface->>Pipeline: Modify spectrogram with prompt
        Pipeline-->>Interface: Return modified spectrogram
        
        Interface->>Converter: Convert back to audio
        Converter-->>Interface: Return modified audio
    end
    
    Interface->>Util: Stitch audio clips with crossfade
    Util-->>Interface: Return combined audio
    
    Interface->>User: Display and offer download of result
```

Sources: [riffusion/streamlit/tasks/audio_to_audio.py:210-324]()

## Key Parameters and Options

The Audio to Audio transformation offers several parameters to control the transformation process:

| Parameter | Description |
|-----------|-------------|
| Prompt | The text description used to guide the audio transformation |
| Denoising Strength | Controls how strongly the prompt affects the audio (0.4 for light, 0.55 for heavy) |
| Seed | Random seed for reproducible results |
| Guidance | Controls how strictly the model follows the text prompt |
| Steps per Sample | Number of denoising steps in the diffusion process |

### Additional Options

- **Interpolation Mode**: Allows blending between two different prompts across the duration of the audio
- **Magic Mix**: An alternative transformation method with different parameters (kmin, kmax, mix factor)
- **High Frequency Mode**: Option to use extended frequency range (20kHz instead of 10kHz)
- **Scheduler Selection**: Different diffusion schedulers for various quality/speed tradeoffs

Sources: [riffusion/streamlit/tasks/audio_to_audio.py:48-166]()

## Technical Implementation

The Audio to Audio transformation is implemented as a Streamlit page within the Riffusion interface. The core components involved are:

```mermaid
graph LR
    subgraph "Key Components"
        AudioToAudio["audio_to_audio.py"] --> StreamlitUtil["streamlit_util.py"]
        AudioToAudio --> SpectrogramConverter["SpectrogramImageConverter"]
        AudioToAudio --> AudioUtil["audio_util.py"]
        
        StreamlitUtil --> RiffusionPipeline["RiffusionPipeline"]
        StreamlitUtil --> ImgToImgPipeline["StableDiffusionImg2ImgPipeline"]
        
        SpectrogramConverter --> SpectrogramParams["SpectrogramParams"]
    end
```

Sources: [riffusion/streamlit/tasks/audio_to_audio.py:1-16](), [riffusion/streamlit/util.py:12-16]()

### Process Flow

The code execution follows these key steps:

1. **User uploads audio**: The system loads the audio file and validates its sample rate
   ```python
   segment = streamlit_util.load_audio_file(audio_file)
   ```

2. **Audio slicing**: The audio is sliced into overlapping clips
   ```python
   clip_segments = slice_audio_into_clips(
       segment=segment,
       clip_start_times=clip_start_times,
       clip_duration_s=clip_duration_s,
   )
   ```

3. **For each clip**:
   - Convert to spectrogram image
   - Resize to ensure dimensions are multiples of 32 (model requirement)
   - Apply img2img transformation using the text prompt
   - Convert back to audio

4. **Stitch audio clips**: The transformed clips are combined with crossfading
   ```python
   combined_segment = audio_util.stitch_segments(result_segments, crossfade_s=overlap_duration_s)
   ```

Sources: [riffusion/streamlit/tasks/audio_to_audio.py:173-330]()

## Interpolation Mode

When interpolation is enabled, the system creates a smooth transition between two different prompts, seeds, or denoising values across the duration of the audio.

```mermaid
graph TD
    subgraph "Interpolation Process"
        AudioClips["Audio Clips"] --> AlphaValues["Calculate Alpha Values"]
        AlphaValues --> Interpolation["Interpolate Between Prompts"]
        
        PromptA["Prompt A"] --> Interpolation
        PromptB["Prompt B"] --> Interpolation
        
        Interpolation --> ModifiedSpectrograms["Modified Spectrograms"]
        ModifiedSpectrograms --> StitchedAudio["Stitched Audio"]
    end
```

This feature is useful for creating smooth transitions between different audio characteristics or for creating evolving soundscapes.

Sources: [riffusion/streamlit/tasks/audio_to_audio.py:109-206]()

## User Interface

The Audio to Audio transformation is available through the Streamlit web interface at the "Audio to Audio" page. The interface provides:

- Upload field for audio files
- Text input for prompt(s)
- Controls for transformation parameters
- Visualization of the original and transformed audio clips
- Download button for the resulting audio

The interface also allows users to see intermediate steps in the process, such as the spectrograms before and after transformation.

Sources: [riffusion/streamlit/tasks/audio_to_audio.py:17-42]()

## Best Practices

For optimal results with Audio to Audio transformation:

- Start with a **denoising strength of 0.4** for subtle changes or **0.55** for more dramatic transformations
- Use **clear, descriptive prompts** that specify the desired instrument, genre, or sound characteristics
- Experiment with different **seeds** to find variations that best match your vision
- When using **interpolation**, choose complementary prompts that create an interesting transition
- For longer audio files, **adjust the clip duration** to balance processing time with transformation quality

Sources: [riffusion/streamlit/tasks/audio_to_audio.py:25-42]()

---

