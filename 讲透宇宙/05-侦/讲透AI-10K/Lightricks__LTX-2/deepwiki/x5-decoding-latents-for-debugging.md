<!-- source: DeepWiki mcp.deepwiki.com · repo Lightricks/LTX-2 · extra page Decoding Latents for Debugging · fetched 2026-11-19 -->

# Decoding Latents for Debugging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/ltx-trainer/scripts/decode_latents.py](packages/ltx-trainer/scripts/decode_latents.py)

</details>



## Purpose and Scope

This page documents the `decode_latents.py` utility script, which verifies the quality of preprocessed training data by decoding latent representations back into pixel and audio space. This tool is essential for debugging the dataset preprocessing pipeline and ensuring that video and audio compression via the VAE does not introduce unacceptable quality degradation.

For information about the preprocessing pipeline that creates these latents, see [Dataset Preparation](5.2). For details on the VAE architectures used for encoding/decoding, see [Video VAE](3.2) and [Audio VAE and Vocoder](3.3).

---

## Why Latent Decoding is Necessary

The LTX-2 training system operates entirely in latent space for efficiency. During preprocessing, raw videos and audio are encoded into compressed latent representations using frozen VAE models. These latents are saved as `.pt` files and loaded during training without ever reconstructing the original pixel/audio data.

This creates a potential blind spot: if the VAE encoding introduces quality issues (e.g., artifacts, loss of detail, audio distortion), the model will be trained on degraded data, leading to poor generation quality. The `decode_latents.py` script addresses this by:

1. Loading preprocessed latent files [packages/ltx-trainer/scripts/decode_latents.py:109-109]().
2. Decoding them back to pixel/audio space using the VAE decoders [packages/ltx-trainer/scripts/decode_latents.py:197-198]().
3. Saving the decoded outputs for visual/audio inspection [packages/ltx-trainer/scripts/decode_latents.py:205-205]().
4. Enabling comparison with the original source files.

**Sources:** [packages/ltx-trainer/scripts/decode_latents.py:3-10](), [packages/ltx-trainer/scripts/decode_latents.py:56-86]()

---

## Script Location and Architecture

```mermaid
graph TB
    subgraph "Training Package Structure"
        TrainerRoot["packages/ltx-trainer/"]
        Scripts["scripts/"]
        DecodeScript["decode_latents.py"]
        
        TrainerRoot --> Scripts
        Scripts --> DecodeScript
    end
    
    subgraph "Data Input"
        LatentFiles["*.pt files"]
        Checkpoint["LTX-2 Checkpoint"]
    end
    
    subgraph "Core Components (ltx_core)"
        VideoVAE["VideoDecoder"]
        AudioVAE["AudioDecoder"]
        Vocoder["Vocoder"]
    end

    subgraph "Loader Helpers (ltx_trainer)"
        LoadVid["load_video_vae_decoder"]
        LoadAud["load_audio_vae_decoder"]
        LoadVoc["load_vocoder"]
    end
    
    DecodeScript -- "reads" --> LatentFiles
    DecodeScript -- "uses" --> LoadVid
    DecodeScript -- "uses" --> LoadAud
    DecodeScript -- "uses" --> LoadVoc
    
    LoadVid -- "loads from" --> Checkpoint
    LoadAud -- "loads from" --> Checkpoint
    LoadVoc -- "loads from" --> Checkpoint

    LoadVid --> VideoVAE
    LoadAud --> AudioVAE
    LoadVoc --> Vocoder
```

**Diagram: Decode Latents Script Architecture**

The script is located at `packages/ltx-trainer/scripts/decode_latents.py`. It leverages specific loader functions from `ltx_trainer.model_loader` to instantiate the necessary VAE components from the LTX-2 checkpoint [packages/ltx-trainer/scripts/decode_latents.py:33-36]().

**Sources:** [packages/ltx-trainer/scripts/decode_latents.py:31-39](), [packages/ltx-trainer/scripts/decode_latents.py:88-99]()

---

## Command-Line Interface

### Basic Usage (Video Only)

```bash
python scripts/decode_latents.py /path/to/latents/dir /path/to/output \
    --model-path /path/to/ltx-checkpoint.safetensors
```

### Parameters

The script uses `typer` for its CLI interface [packages/ltx-trainer/scripts/decode_latents.py:231-255]().

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `latents_dir` | Path | Yes | Directory containing latent `.pt` files [packages/ltx-trainer/scripts/decode_latents.py:232-232]() |
| `output_dir` | Path | Yes | Directory where decoded videos/audio will be saved [packages/ltx-trainer/scripts/decode_latents.py:233-233]() |
| `--model-path` | Path | Yes | Path to LTX-2 checkpoint file or split pack [packages/ltx-trainer/scripts/decode_latents.py:234-234]() |
| `--with-audio` | bool | No | If specified, decode audio latents [packages/ltx-trainer/scripts/decode_latents.py:236-236]() |
| `--vae-tiling` | bool | No | Enable VAE tiling for large resolutions [packages/ltx-trainer/scripts/decode_latents.py:235-235]() |
| `--video-vae-path`| Path | No | Standalone video VAE path for split packs [packages/ltx-trainer/scripts/decode_latents.py:237-237]() |
| `--audio-vae-path`| Path | No | Standalone audio VAE path for split packs [packages/ltx-trainer/scripts/decode_latents.py:238-238]() |

**Sources:** [packages/ltx-trainer/scripts/decode_latents.py:231-255]()

---

## Decoding Pipeline Workflow

```mermaid
graph TB
    subgraph "LatentsDecoder Initialization"
        Init["LatentsDecoder.__init__"]
        LoadModels["LatentsDecoder._load_model"]
        ResolvePaths["resolve_video_vae_path / resolve_audio_vae_path"]
        Init --> ResolvePaths
        ResolvePaths --> LoadModels
    end

    subgraph "Video Processing Flow"
        DecodeCall["LatentsDecoder.decode"]
        FindFiles["Path.rglob(*.pt)"]
        ProcessFile["LatentsDecoder._process_file"]
        VAEDecode["VideoDecoder.decode"]
        SaveVid["save_video"]

        DecodeCall --> FindFiles
        FindFiles --> ProcessFile
        ProcessFile --> VAEDecode
        VAEDecode --> SaveVid
    end

    subgraph "Audio Processing Flow"
        DecodeAudioCall["LatentsDecoder.decode_audio"]
        ProcessAudioFile["LatentsDecoder._process_audio_file"]
        AudioVAEDecode["AudioDecoder.decode"]
        VocoderDecode["Vocoder.decode"]
        SaveAudio["torchaudio.save"]

        DecodeAudioCall --> ProcessAudioFile
        ProcessAudioFile --> AudioVAEDecode
        AudioVAEDecode --> VocoderDecode
        VocoderDecode --> SaveAudio
    end
```

**Diagram: Decoding Pipeline Data Flow**

### Internal Processing Steps

1. **Initialization**: The `LatentsDecoder` class is initialized. It resolves paths for video and audio VAEs [packages/ltx-trainer/scripts/decode_latents.py:82-86]() and loads the `VideoDecoder` and optionally the `AudioDecoder` and `Vocoder` using `bfloat16` precision [packages/ltx-trainer/scripts/decode_latents.py:88-99]().

2. **File Discovery**: The `decode` method recursively finds all `.pt` files in the provided directory using `rglob("*.pt")` [packages/ltx-trainer/scripts/decode_latents.py:109-109]().

3. **Video Decoding**:
    - Latents are loaded from disk [packages/ltx-trainer/scripts/decode_latents.py:184-184]().
    - If `vae_tiling` is enabled, a `DimensionSizeConfig` and `TileSizeConfig` are created using default spatial (512px) and temporal (128 frames) parameters [packages/ltx-trainer/scripts/decode_latents.py:189-195]().
    - The `vae.decode` function is called with these latents [packages/ltx-trainer/scripts/decode_latents.py:197-198]().
    - The resulting pixels are saved as an MP4 using `save_video` [packages/ltx-trainer/scripts/decode_latents.py:205-205]().

4. **Audio Decoding** (if `--with-audio`):
    - Audio latents are loaded [packages/ltx-trainer/scripts/decode_latents.py:215-215]().
    - The `audio_vae.decode` method produces a latent representation [packages/ltx-trainer/scripts/decode_latents.py:217-217]().
    - The `vocoder.decode` method converts this into a raw waveform [packages/ltx-trainer/scripts/decode_latents.py:218-218]().
    - The waveform is saved as a WAV file [packages/ltx-trainer/scripts/decode_latents.py:226-227]().

**Sources:** [packages/ltx-trainer/scripts/decode_latents.py:101-228]()

---

## Tiling Configurations

For high-resolution videos that exceed VRAM, the script supports tiling during video decoding. The default tiling parameters are:

| Parameter | Default Value | Constraints |
|-----------|---------------|-------------|
| `tile_size_pixels` | 512 | ≥64, divisible by 32 [packages/ltx-trainer/scripts/decode_latents.py:42-42]() |
| `tile_overlap_pixels` | 128 | divisible by 32 [packages/ltx-trainer/scripts/decode_latents.py:43-43]() |
| `tile_size_frames` | 128 | ≥16, divisible by 8 [packages/ltx-trainer/scripts/decode_latents.py:44-44]() |
| `tile_overlap_frames` | 24 | divisible by 8 [packages/ltx-trainer/scripts/decode_latents.py:45-45]() |

These are applied via the `DimensionSizeConfig` and `TileSizeConfig` classes from `ltx_core.model.video_vae` [packages/ltx-trainer/scripts/decode_latents.py:189-195]().

**Sources:** [packages/ltx-trainer/scripts/decode_latents.py:42-45](), [packages/ltx-trainer/scripts/decode_latents.py:189-195]()

---

## Common Debugging Scenarios

### Verifying Preprocessing Quality
Run the script on a subset of your precomputed latents. If the decoded video looks significantly worse than the original (e.g., severe blocking or color shifts), check if the VAE used during `process_dataset.py` matches the one used for decoding.

### Diagnosing Audio Distortion
If the audio in the decoded WAV file is distorted, verify that the `Vocoder` weights were correctly loaded from the checkpoint. The script specifically checks for the presence of the `audio_vae` and `vocoder` before attempting audio decoding [packages/ltx-trainer/scripts/decode_latents.py:153-155]().

### Out-of-Memory (OOM) Errors
If decoding fails with OOM, ensure the `--vae-tiling` flag is enabled [packages/ltx-trainer/scripts/decode_latents.py:235-235](). This activates the tiled decoding logic in `_process_file` [packages/ltx-trainer/scripts/decode_latents.py:189-198]().

**Sources:** [packages/ltx-trainer/scripts/decode_latents.py:153-155](), [packages/ltx-trainer/scripts/decode_latents.py:189-198](), [packages/ltx-trainer/scripts/decode_latents.py:235-235]()

---

