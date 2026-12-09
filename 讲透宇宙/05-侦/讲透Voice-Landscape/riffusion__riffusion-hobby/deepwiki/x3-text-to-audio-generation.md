<!-- source: DeepWiki mcp.deepwiki.com · repo riffusion/riffusion-hobby · extra page Text to Audio Generation · fetched 2026-12-09 -->

# Text to Audio Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [riffusion/streamlit/tasks/text_to_audio.py](riffusion/streamlit/tasks/text_to_audio.py)
- [riffusion/streamlit/tasks/text_to_audio_batch.py](riffusion/streamlit/tasks/text_to_audio_batch.py)
- [riffusion/streamlit/util.py](riffusion/streamlit/util.py)

</details>



This document describes the Text to Audio Generation feature in Riffusion, which allows users to generate audio clips directly from text prompts. For information about transforming existing audio using text prompts, see [Audio to Audio Transformation](#3.2.2).

## Overview

The Text to Audio Generation feature provides a straightforward interface for creating audio content using natural language descriptions. This process leverages Riffusion's core pipeline to convert text prompts into spectrograms (visual representations of audio), which are then transformed into playable audio files.

```mermaid
graph TD
    subgraph "Text to Audio Process"
        prompt["Text Prompt"] --> StableDiffusion["Stable Diffusion Pipeline"]
        neg_prompt["Negative Prompt (Optional)"] --> StableDiffusion
        seed["Seed Value"] --> StableDiffusion
        StableDiffusion --> SpectrogramImage["Spectrogram Image"]
        SpectrogramImage --> SpectrogramConverter["Spectrogram Image Converter"]
        SpectrogramParams["Spectrogram Parameters"] --> SpectrogramConverter
        SpectrogramConverter --> AudioSegment["Audio Segment"]
        AudioSegment --> AudioFile["Audio File (MP3, WAV, etc.)"]
    end
```

Sources: [riffusion/streamlit/tasks/text_to_audio.py:93-117](), [riffusion/streamlit/util.py:148-227]()

## Interface

The Text to Audio Generation feature is implemented as a Streamlit interface, providing an intuitive web-based UI for users to interact with the system.

### Main Controls

The interface offers the following primary controls:

- **Prompt**: The text description of the audio you want to generate
- **Negative Prompt**: Text describing elements you want to avoid in the generated audio
- **Number of Clips**: How many variations to generate (with incrementing seeds)
- **Seed**: Starting random seed that determines the output variation
- **Device**: Computing device to use (CUDA recommended for GPU acceleration)
- **Output Format**: Audio file format (MP3, WAV, etc.)

### Advanced Settings

Additional parameters available in the sidebar:

- **Inference Steps**: Number of denoising steps (higher = better quality but slower)
- **Width**: Spectrogram image width (affects audio length)
- **Guidance**: How strictly the model follows the text prompt (higher = more faithful to prompt)
- **Scheduler**: Diffusion scheduler algorithm 
- **Use 20kHz**: Option to generate higher-frequency audio (up to 20kHz vs the default 10kHz)

Sources: [riffusion/streamlit/tasks/text_to_audio.py:27-71]()

## Technical Implementation

The implementation follows a pipeline architecture that connects various components to transform text into audio.

```mermaid
sequenceDiagram
    participant User
    participant StreamlitUI as "Streamlit UI (text_to_audio.py)"
    participant Pipeline as "StableDiffusion Pipeline"
    participant Converter as "SpectrogramImageConverter"
    
    User->>StreamlitUI: Enter prompt and parameters
    Note over StreamlitUI: Validate inputs
    
    StreamlitUI->>Pipeline: run_txt2img(prompt, steps, guidance, seed...)
    Note over Pipeline: Generate spectrogram image
    Pipeline-->>StreamlitUI: Return spectrogram image
    
    StreamlitUI->>Converter: audio_segment_from_spectrogram_image(image, params)
    Note over Converter: Convert image to audio using Griffin-Lim algorithm
    Converter-->>StreamlitUI: Return audio segment
    
    StreamlitUI->>User: Display and offer download of audio
```

Sources: [riffusion/streamlit/tasks/text_to_audio.py:92-117](), [riffusion/streamlit/util.py:148-227]()

### Key Functions

The process relies on several core functions:

1. `run_txt2img()`: Cached function that handles text-to-image generation using Stable Diffusion
   - Located in [riffusion/streamlit/util.py:148-184]()
   - Takes parameters for prompt, steps, guidance, seed, etc.
   - Returns a spectrogram image

2. `audio_segment_from_spectrogram_image()`: Converts spectrogram images to audio
   - Located in [riffusion/streamlit/util.py:205-212]()
   - Uses the SpectrogramImageConverter with specific parameters
   - Returns a pydub AudioSegment

3. `display_and_download_audio()`: Handles the UI for playing and downloading audio
   - Located in [riffusion/streamlit/util.py:417-436]()
   - Provides proper file naming and format handling

Sources: [riffusion/streamlit/util.py:148-184](), [riffusion/streamlit/util.py:205-212](), [riffusion/streamlit/util.py:417-436]()

## Spectrogram Parameters

The audio generation quality and characteristics are determined by the spectrogram parameters:

| Parameter | Default Value | High-Quality Setting | Description |
|-----------|---------------|----------------------|-------------|
| min_frequency | 0 Hz | 10 Hz | Lowest frequency in the spectrogram |
| max_frequency | 10,000 Hz | 20,000 Hz | Highest frequency in the spectrogram |
| sample_rate | 22,050 Hz | 44,100 Hz | Audio sampling rate |
| stereo | False | True | Whether to generate stereo audio |

These parameters can be adjusted to balance quality and computational requirements. The "Use 20kHz" checkbox in the interface enables high-quality settings.

Sources: [riffusion/streamlit/tasks/text_to_audio.py:77-89]()

## Batch Processing

For generating multiple audio clips from different prompts, Riffusion provides a batch processing interface. This feature allows users to:

1. Upload a JSON file containing multiple prompts and parameters
2. Generate audio for all entries in a single operation
3. Optionally save all outputs to disk

### Batch JSON Format

```json
{
  "params": {
    "checkpoint": "riffusion/riffusion-model-v1",
    "scheduler": "DPMSolverMultistepScheduler",
    "num_inference_steps": 50,
    "guidance": 7.0,
    "width": 512
  },
  "entries": [
    {
      "prompt": "Church bells",
      "seed": 42
    },
    {
      "prompt": "electronic beats",
      "negative_prompt": "drums",
      "seed": 100
    }
  ]
}
```

The batch processing system executes the same text-to-image-to-audio pipeline on each entry, creating a collection of audio clips with the specified characteristics.

Sources: [riffusion/streamlit/tasks/text_to_audio_batch.py:10-36](), [riffusion/streamlit/tasks/text_to_audio_batch.py:132-178]()

## Tips for Effective Prompts

The quality and characteristics of the generated audio depend significantly on the text prompts provided. Here are some tips for creating effective prompts:

- Be specific about musical elements (instruments, genre, tempo, mood)
- Use descriptive adjectives (smooth, energetic, distorted)
- Mention specific artists or styles for stylistic references
- Use negative prompts to avoid unwanted elements

Example: "A smooth jazz piano solo with light percussion and warm bass, inspired by Bill Evans" will likely produce better results than simply "jazz music".

## Under the Hood

Behind the scenes, text-to-audio generation uses a modified Stable Diffusion model trained specifically for audio spectrograms. The process involves:

1. Encoding the text prompt using a CLIP text encoder
2. Generating a spectrogram image using a diffusion model
3. Converting the spectrogram image back to audio using the Griffin-Lim algorithm for phase reconstruction

This approach allows leveraging powerful image generation capabilities for audio creation, with the spectrogram serving as an intermediate representation that bridges the visual and audio domains.

Sources: [riffusion/streamlit/util.py:52-77](), [riffusion/streamlit/util.py:187-227]()

---

