<!-- source: DeepWiki mcp.deepwiki.com · repo ace-step/ACE-Step · page 7 Advanced Topics · fetched 2026-12-09 -->

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [acestep/language_segmentation/language_filters.py](acestep/language_segmentation/language_filters.py)
- [acestep/music_dcae/music_dcae_pipeline.py](acestep/music_dcae/music_dcae_pipeline.py)
- [acestep/music_dcae/music_vocoder.py](acestep/music_dcae/music_vocoder.py)
- [acestep/pipeline_ace_step.py](acestep/pipeline_ace_step.py)
- [colab_inference.ipynb](colab_inference.ipynb)

</details>



This page covers specialized technical aspects of the ACE-Step system that require deeper understanding of the implementation details. Topics include the audio processing pipeline (DCAE encoder/decoder, vocoder architecture, overlapped decoding strategy), multilingual support mechanisms (language detection, tokenization), the FlowEdit algorithm for semantic audio editing, and SSL training objectives.

For general pipeline usage and generation tasks, see [ACEStepPipeline](#2). For standard training workflows, see [Training System](#5). For deployment and optimization strategies, see [Deployment and Optimization](#6).

---

## Audio Processing Pipeline

The audio processing pipeline in ACE-Step operates in three stages: encoding audio to latent representations via DCAE, processing latents through the diffusion transformer, and decoding latents back to audio via DCAE and vocoder. This section details the technical implementation of each stage.

### DCAE Encoder-Decoder Architecture

```mermaid
graph TB
    subgraph "Encoding Path"
        AUDIO_IN["Audio Input<br/>48kHz Stereo<br/>N x 2 x T"]
        RESAMPLE_ENC["torchaudio.transforms.Resample<br/>48kHz → 44.1kHz"]
        MEL_FORWARD["MusicDCAE.forward_mel()<br/>LogMelSpectrogram"]
        MEL_NORM["Mel Normalization<br/>min=-11.0, max=3.0"]
        DCAE_ENC["AutoencoderDC.encoder<br/>Diffusers Model"]
        LATENT_SCALE["Latent Scaling<br/>shift=-1.9091<br/>scale=0.1786"]
        LATENT_OUT["Latent Output<br/>N x 8 x 16 x T'<br/>T'=T/4096"]
    end
    
    subgraph "Decoding Path - Standard"
        LATENT_IN["Latent Input<br/>N x 8 x 16 x T'"]
        LATENT_UNSCALE["Inverse Scaling"]
        DCAE_DEC["AutoencoderDC.decoder<br/>Mel Reconstruction"]
        MEL_DENORM["Mel Denormalization"]
        VOCODER_BACKBONE["ConvNeXtEncoder<br/>Feature Processing"]
        HIFIGAN_GEN["HiFiGANGenerator<br/>Upsampling + ResBlocks"]
        AUDIO_OUT_STD["Audio Output<br/>44.1kHz → 48kHz"]
    end
    
    subgraph "Decoding Path - Overlapped"
        LATENT_IN_OV["Latent Input"]
        DCAE_WINDOWS["DCAE Windowing<br/>win_len=512 latent<br/>hop=256 latent"]
        MEL_STITCH["Mel Stitching<br/>Overlap-Add"]
        VOC_WINDOWS["Vocoder Windowing<br/>win=262144 samples<br/>overlap=1024"]
        CROSSFADE["Crossfade<br/>128 samples"]
        AUDIO_OUT_OV["Audio Output"]
    end
    
    AUDIO_IN --> RESAMPLE_ENC
    RESAMPLE_ENC --> MEL_FORWARD
    MEL_FORWARD --> MEL_NORM
    MEL_NORM --> DCAE_ENC
    DCAE_ENC --> LATENT_SCALE
    LATENT_SCALE --> LATENT_OUT
    
    LATENT_IN --> LATENT_UNSCALE
    LATENT_UNSCALE --> DCAE_DEC
    DCAE_DEC --> MEL_DENORM
    MEL_DENORM --> VOCODER_BACKBONE
    VOCODER_BACKBONE --> HIFIGAN_GEN
    HIFIGAN_GEN --> AUDIO_OUT_STD
    
    LATENT_IN_OV --> DCAE_WINDOWS
    DCAE_WINDOWS --> MEL_STITCH
    MEL_STITCH --> VOC_WINDOWS
    VOC_WINDOWS --> CROSSFADE
    CROSSFADE --> AUDIO_OUT_OV
```

**Sources:** [acestep/music_dcae/music_dcae_pipeline.py:30-144](), [acestep/music_dcae/music_dcae_pipeline.py:146-353]()

### Encoding Process

The `MusicDCAE.encode()` method converts audio waveforms to latent representations:

1. **Resampling**: Input audio at any sample rate is resampled to 44.1kHz using `torchaudio.transforms.Resample` [acestep/music_dcae/music_dcae_pipeline.py:86-92](). The resampler is cached as `self.resampler` at initialization.

2. **Padding**: Audio is padded to be divisible by `8 * 512 = 4096` samples to ensure alignment with the latent temporal stride [acestep/music_dcae/music_dcae_pipeline.py:94-98]().

3. **Mel Spectrogram Generation**: The `forward_mel()` method uses `LogMelSpectrogram` from the vocoder to generate mel spectrograms with 128 mel bins, 2048 FFT size, and 512 hop length [acestep/music_dcae/music_dcae_pipeline.py:68-74]().

4. **Normalization**: Mel values are normalized from range `[-11.0, 3.0]` to `[-1.0, 1.0]` using the transform `(mel - min) / (max - min)` followed by `Normalize(0.5, 0.5)` [acestep/music_dcae/music_dcae_pipeline.py:101-102]().

5. **Latent Encoding**: The normalized mel is passed through `AutoencoderDC.encoder` which performs 8× temporal downsampling, reducing mel frames to latent frames [acestep/music_dcae/music_dcae_pipeline.py:104-107]().

6. **Latent Scaling**: The latent is scaled using `(latent - shift_factor) * scale_factor` where `shift_factor = -1.9091` and `scale_factor = 0.1786` [acestep/music_dcae/music_dcae_pipeline.py:111]().

The temporal compression ratio from audio samples to latent frames is **4096:1** (44.1kHz audio: 512 samples per mel frame × 8 mel frames per latent frame = 4096 samples per latent frame).

**Sources:** [acestep/music_dcae/music_dcae_pipeline.py:76-112]()

### Standard Decoding Process

The `MusicDCAE.decode()` method reconstructs audio from latents:

1. **Inverse Latent Scaling**: Applied as `latent / scale_factor + shift_factor` [acestep/music_dcae/music_dcae_pipeline.py:116]().

2. **DCAE Decoding**: `AutoencoderDC.decoder` upsamples latents 8× to reconstruct mel spectrograms [acestep/music_dcae/music_dcae_pipeline.py:121]().

3. **Mel Denormalization**: Inverse transform to recover original mel value range [acestep/music_dcae/music_dcae_pipeline.py:122-123]().

4. **Vocoder Processing**: Each mel channel is decoded separately to reduce VRAM footprint [acestep/music_dcae/music_dcae_pipeline.py:126-129]():
   - `wav_ch1 = self.vocoder.decode(mels[:,0,:,:])`
   - `wav_ch2 = self.vocoder.decode(mels[:,1,:,:])`
   - Channels are concatenated after decoding

5. **Resampling**: If target sample rate differs from 44.1kHz, waveforms are resampled [acestep/music_dcae/music_dcae_pipeline.py:131-137]().

**Sources:** [acestep/music_dcae/music_dcae_pipeline.py:114-144]()

### Overlapped Decoding Strategy

For long-form audio generation (>30 seconds), the overlapped decoding strategy in `MusicDCAE.decode_overlap()` reduces VRAM usage by processing audio in windows with overlap-add reconstruction.

#### DCAE Windowing Parameters

| Parameter | Value | Description |
|-----------|-------|-------------|
| `dcae_win_len_latent` | 512 | Window length in latent domain [acestep/music_dcae/music_dcae_pipeline.py:162]() |
| `dcae_mel_win_len` | 4096 | Mel window length (512 × 8) [acestep/music_dcae/music_dcae_pipeline.py:164]() |
| `dcae_anchor_offset` | 128 | Offset from anchor to window start [acestep/music_dcae/music_dcae_pipeline.py:166]() |
| `dcae_anchor_hop` | 256 | Hop between anchor points [acestep/music_dcae/music_dcae_pipeline.py:168]() |
| `dcae_mel_overlap_len` | 1024 | Overlap length to trim/blend [acestep/music_dcae/music_dcae_pipeline.py:170]() |

**Sources:** [acestep/music_dcae/music_dcae_pipeline.py:160-170]()

#### Vocoder Windowing Parameters

| Parameter | Value | Description |
|-----------|-------|-------------|
| `vocoder_win_len_audio` | 262144 | Audio samples per window (512 × 512) [acestep/music_dcae/music_dcae_pipeline.py:174]() |
| `vocoder_overlap_len_audio` | 1024 | Audio samples for overlap [acestep/music_dcae/music_dcae_pipeline.py:176]() |
| `vocoder_hop_len_audio` | 260096 | Hop size (win - 2×overlap) [acestep/music_dcae/music_dcae_pipeline.py:178]() |
| `vocoder_input_mel_frames_per_block` | 512 | Mel frames fed to vocoder [acestep/music_dcae/music_dcae_pipeline.py:180]() |
| `crossfade_len_audio` | 128 | Samples for crossfading [acestep/music_dcae/music_dcae_pipeline.py:182]() |

**Sources:** [acestep/music_dcae/music_dcae_pipeline.py:172-182]()

#### Windowing Algorithm

```mermaid
graph TB
    START["Start with Latent<br/>Shape: 1 x 8 x 16 x T_latent"]
    
    subgraph "DCAE Stage"
        COMPUTE_ANCHORS["Compute Anchor Points<br/>range(offset, len-offset, hop)"]
        DCAE_LOOP["For each anchor:"]
        SLICE_LATENT["Slice latent window<br/>[anchor-offset : anchor-offset+win_len]"]
        DECODE_WINDOW["AutoencoderDC.decoder produces<br/>fixed-length mel output"]
        TRIM_OVERLAP["Trim overlap regions<br/>first: trim end<br/>middle: trim both<br/>last: trim start"]
        CONCAT_MEL["Concatenate mel segments<br/>Result: 1 x 8 x 128 x T_mel"]
    end
    
    subgraph "Vocoder Stage"
        INIT_VOCODER["Initial vocoder window<br/>mel[:vocoder_input_mel_frames]"]
        VOCODER_LOOP["While p_audio < total_audio_len:"]
        COMPUTE_MEL_SLICE["Compute mel slice<br/>mel[p_audio/512 : p_audio/512+512]"]
        VOCODER_DECODE["ADaMoSHiFiGANV1.decode<br/>produces audio window"]
        CROSSFADE_APPLY["Crossfade with previous<br/>128 sample linear blend"]
        APPEND_AUDIO["Append non-overlapping part"]
        INCREMENT["p_audio += hop_len"]
    end
    
    RESAMPLE["Optional Resample<br/>44.1kHz → target_sr"]
    TRUNCATE["Truncate to target length<br/>based on original latent frames"]
    END["Final Audio Output"]
    
    START --> COMPUTE_ANCHORS
    COMPUTE_ANCHORS --> DCAE_LOOP
    DCAE_LOOP --> SLICE_LATENT
    SLICE_LATENT --> DECODE_WINDOW
    DECODE_WINDOW --> TRIM_OVERLAP
    TRIM_OVERLAP --> DCAE_LOOP
    DCAE_LOOP --> CONCAT_MEL
    
    CONCAT_MEL --> INIT_VOCODER
    INIT_VOCODER --> VOCODER_LOOP
    VOCODER_LOOP --> COMPUTE_MEL_SLICE
    COMPUTE_MEL_SLICE --> VOCODER_DECODE
    VOCODER_DECODE --> CROSSFADE_APPLY
    CROSSFADE_APPLY --> APPEND_AUDIO
    APPEND_AUDIO --> INCREMENT
    INCREMENT --> VOCODER_LOOP
    
    VOCODER_LOOP --> RESAMPLE
    RESAMPLE --> TRUNCATE
    TRUNCATE --> END
```

**Sources:** [acestep/music_dcae/music_dcae_pipeline.py:186-353]()

The overlapped decoding is enabled by passing `overlapped_decode=True` to `ACEStepPipeline.__init__()` [acestep/pipeline_ace_step.py:105]() and is used automatically in the pipeline's `__call__` method when `self.overlapped_decode` is `True` [acestep/pipeline_ace_step.py:1297-1301]().

### Vocoder Architecture

The `ADaMoSHiFiGANV1` vocoder combines a ConvNeXt backbone with a HiFiGAN generator:

```mermaid
graph LR
    MEL_IN["Mel Input<br/>C x 128 x T"]
    
    subgraph "ConvNeXtEncoder Backbone"
        STEM["Stem Conv<br/>C → 128 channels<br/>kernel=7"]
        STAGE1["Stage 1<br/>3 ConvNeXt Blocks<br/>128 channels"]
        DOWNSAMPLE1["Downsample<br/>128 → 256"]
        STAGE2["Stage 2<br/>3 ConvNeXt Blocks<br/>256 channels"]
        DOWNSAMPLE2["Downsample<br/>256 → 384"]
        STAGE3["Stage 3<br/>9 ConvNeXt Blocks<br/>384 channels"]
        DOWNSAMPLE3["Downsample<br/>384 → 512"]
        STAGE4["Stage 4<br/>3 ConvNeXt Blocks<br/>512 channels"]
        NORM["LayerNorm"]
    end
    
    subgraph "HiFiGANGenerator Head"
        PRE_CONV["Pre Conv<br/>512 → 1024<br/>kernel=13"]
        UP1["ConvTranspose 1<br/>1024 → 512<br/>upsample 4x"]
        RES1["3 ResBlock1"]
        UP2["ConvTranspose 2<br/>512 → 256<br/>upsample 4x"]
        RES2["3 ResBlock1"]
        UP3_7["ConvTranspose 3-7<br/>5 more upsample layers<br/>2x each"]
        RES3_7["ResBlocks"]
        POST_CONV["Post Conv + Tanh<br/>→ 1 channel<br/>kernel=13"]
    end
    
    AUDIO_OUT["Audio Output<br/>1 x T_audio"]
    
    MEL_IN --> STEM
    STEM --> STAGE1
    STAGE1 --> DOWNSAMPLE1
    DOWNSAMPLE1 --> STAGE2
    STAGE2 --> DOWNSAMPLE2
    DOWNSAMPLE2 --> STAGE3
    STAGE3 --> DOWNSAMPLE3
    DOWNSAMPLE3 --> STAGE4
    STAGE4 --> NORM
    
    NORM --> PRE_CONV
    PRE_CONV --> UP1
    UP1 --> RES1
    RES1 --> UP2
    UP2 --> RES2
    RES2 --> UP3_7
    UP3_7 --> RES3_7
    RES3_7 --> POST_CONV
    POST_CONV --> AUDIO_OUT
```

**Sources:** [acestep/music_dcae/music_vocoder.py:492-571]()

The ConvNeXt backbone provides feature processing with configurable depths `[3, 3, 9, 3]` and dimensions `[128, 256, 384, 512]` [acestep/music_dcae/music_vocoder.py:498-500](). The HiFiGAN generator upsamples by factors `(4, 4, 2, 2, 2, 2, 2)` for total 512× upsampling [acestep/music_dcae/music_vocoder.py:502](), matching the mel hop length of 512 samples.

**Sources:** [acestep/music_dcae/music_vocoder.py:188-264](), [acestep/music_dcae/music_vocoder.py:368-490](), [acestep/music_dcae/music_vocoder.py:492-571]()

---

## Multilingual Support

ACE-Step supports multilingual lyric processing through language detection and language-specific tokenization. The system handles 17 languages with specialized pronunciation rules for Chinese, Japanese, and Korean.

### Language Detection System

```mermaid
graph TB
    LYRIC_INPUT["Lyric Text Input<br/>Multi-line String"]
    SPLIT_LINES["Split by Newlines"]
    
    subgraph "Per-Line Processing"
        LINE["Process Line"]
        LANG_DETECT["LangSegment.getTexts()<br/>Language Detection"]
        GET_COUNTS["LangSegment.getCounts()<br/>Language Frequency"]
        SELECT_LANG["Select Primary Language<br/>Skip 'en' if secondary exists"]
        LANG_MAPPING["Map to Support Languages<br/>spa→es, zh-*→zh"]
        CHECK_SUPPORT{"Language<br/>Supported?"}
        FALLBACK["Fallback to 'en'"]
    end
    
    subgraph "Tokenization"
        STRUCTURE_CHECK{"Structure Pattern<br/>[...]?"}
        ENCODE_EN["VoiceBpeTokenizer.encode(line, 'en')"]
        ENCODE_LANG["VoiceBpeTokenizer.encode(line, lang)"]
        TOKEN_LIST["Token IDs List"]
    end
    
    LYRIC_INPUT --> SPLIT_LINES
    SPLIT_LINES --> LINE
    LINE --> LANG_DETECT
    LANG_DETECT --> GET_COUNTS
    GET_COUNTS --> SELECT_LANG
    SELECT_LANG --> LANG_MAPPING
    LANG_MAPPING --> CHECK_SUPPORT
    CHECK_SUPPORT -->|Yes| STRUCTURE_CHECK
    CHECK_SUPPORT -->|No| FALLBACK
    FALLBACK --> STRUCTURE_CHECK
    
    STRUCTURE_CHECK -->|Yes| ENCODE_EN
    STRUCTURE_CHECK -->|No| ENCODE_LANG
    ENCODE_EN --> TOKEN_LIST
    ENCODE_LANG --> TOKEN_LIST
```

**Sources:** [acestep/pipeline_ace_step.py:426-469](), [acestep/pipeline_ace_step.py:60-78]()

### Supported Languages and Token IDs

The pipeline maps languages to special token IDs that condition the lyric encoder:

| Language | Code | Token ID | Language | Code | Token ID |
|----------|------|----------|----------|------|----------|
| English | `en` | 259 | Russian | `ru` | 267 |
| German | `de` | 260 | Czech | `cs` | 293 |
| French | `fr` | 262 | Polish | `pl` | 294 |
| Spanish | `es` | 284 | Turkish | `tr` | 295 |
| Italian | `it` | 285 | Dutch | `nl` | 297 |
| Portuguese | `pt` | 286 | Arabic | `ar` | 5022 |
| Chinese | `zh` | 5023 | Japanese | `ja` | 5412 |
| Hungarian | `hu` | 5753 | Korean | `ko` | 6152 |
| Hindi | `hi` | 6680 | | | |

**Sources:** [acestep/pipeline_ace_step.py:60-78]()

### Tokenization Implementation

The `tokenize_lyrics()` method processes lyrics line-by-line [acestep/pipeline_ace_step.py:438-469]():

1. **Line Splitting**: Lyrics are split by newlines, with empty lines encoded as token `[2]` (separator).

2. **Language Detection**: Each line is passed through `LangSegment.getTexts()` which returns language frequency counts [acestep/pipeline_ace_step.py:429-436](). If English is the primary language but a secondary language exists, the secondary language is selected.

3. **Language Mapping**: 
   - Spanish variants (`spa`) map to `es`
   - Chinese variants (`zh-cn`, `zh-tw`) map to `zh`
   - Unsupported languages fall back to `en`

4. **Structure Pattern Handling**: Lines matching `structure_pattern = re.compile(r"\[.*?\]")` (like `[Verse]`, `[Chorus]`) are always encoded as English [acestep/pipeline_ace_step.py:80](), [acestep/pipeline_ace_step.py:457-458]().

5. **BPE Encoding**: The `VoiceBpeTokenizer.encode(line, lang)` method generates token IDs using language-specific pronunciation rules [acestep/pipeline_ace_step.py:460]().

6. **Token Assembly**: Token sequences are assembled as `[261, ...tokens..., 2, ...tokens..., 2]` where:
   - `261` is the start token
   - `2` is the line separator
   - Token IDs represent phonemes/characters

**Sources:** [acestep/pipeline_ace_step.py:438-469]()

### Language Filter Configuration

The language detection system uses a filter list from `language_filters.default` containing 99 language codes [acestep/language_segmentation/language_filters.py:1-99](). The filter is initialized in the pipeline constructor:

```python
lang_segment = LangSegment()
lang_segment.setfilters(language_filters.default)
```

**Sources:** [acestep/pipeline_ace_step.py:216-218](), [acestep/language_segmentation/language_filters.py:1-99]()

### Integration with ConformerEncoder

The tokenized lyric sequences are processed by the `ConformerEncoder` in the transformer model. The encoder receives:

- `lyric_token_idx`: Token ID sequence [acestep/pipeline_ace_step.py:509]()
- `lyric_mask`: Binary mask indicating valid tokens [acestep/pipeline_ace_step.py:510]()

During inference, the lyric embeddings are concatenated with text prompt embeddings and used as conditioning for the diffusion process [acestep/pipeline_ace_step.py:996-999]().

**Sources:** [acestep/pipeline_ace_step.py:996-999](), [acestep/pipeline_ace_step.py:509-510]()

---

## FlowEdit Algorithm

FlowEdit is a flow-matching based editing algorithm that enables semantic modifications to audio while preserving structural information. Unlike standard diffusion editing which requires noise inversion, FlowEdit operates directly in the probability flow ODE framework.

### Algorithm Overview

```mermaid
graph TB
    START["Input: Source Audio x_src<br/>Source Conditions c_src<br/>Target Conditions c_tgt"]
    
    ENCODE["MusicDCAE.encode()<br/>x_src → latent z_src"]
    
    subgraph "FlowEdit Diffusion Process"
        INIT["Initialize z_edit = z_src<br/>x_tar = None<br/>t = 1.0 (noise)"]
        
        TIMESTEP_LOOP["For t in timesteps[n_min:n_max]:"]
        
        subgraph "Velocity Calculation Loop"
            NOISE_LOOP["For k in range(n_avg):"]
            FWD_NOISE["Sample forward noise ε"]
            Z_SRC_T["z_src(t) = (1-t)x_src + t·ε"]
            Z_TAR_T["z_tar(t) = z_edit + z_src(t) - x_src"]
            
            CALC_V_SRC["V_src = ACEStepTransformer2DModel(z_src(t), c_src, t)"]
            CALC_V_TAR["V_tar = ACEStepTransformer2DModel(z_tar(t), c_tgt, t)"]
            V_DELTA["V_delta += (V_tar - V_src) / n_avg"]
        end
        
        EULER_STEP["z_edit = z_edit + (t_next - t) · V_delta"]
        
        TRANSITION{"t >= n_max?"}
        
        REGULAR_SAMPLE["Regular Sampling Phase<br/>Sample x_tar with c_tgt<br/>for last n_min steps"]
    end
    
    DECODE["MusicDCAE.decode() or decode_overlap()<br/>z_edit or x_tar → audio"]
    END["Output: Edited Audio"]
    
    START --> ENCODE
    ENCODE --> INIT
    INIT --> TIMESTEP_LOOP
    TIMESTEP_LOOP --> NOISE_LOOP
    NOISE_LOOP --> FWD_NOISE
    FWD_NOISE --> Z_SRC_T
    Z_SRC_T --> Z_TAR_T
    Z_TAR_T --> CALC_V_SRC
    CALC_V_SRC --> CALC_V_TAR
    CALC_V_TAR --> V_DELTA
    V_DELTA --> NOISE_LOOP
    NOISE_LOOP --> EULER_STEP
    EULER_STEP --> TRANSITION
    TRANSITION -->|No| TIMESTEP_LOOP
    TRANSITION -->|Yes| REGULAR_SAMPLE
    REGULAR_SAMPLE --> DECODE
    DECODE --> END
```

**Sources:** [acestep/pipeline_ace_step.py:565-767]()

### Mathematical Formulation

FlowEdit operates on the probability flow ODE of the form:

```
dz/dt = V(z, c, t)
```

where `V` is the velocity field predicted by the transformer. The core insight is computing the velocity difference:

```
V_delta = V(z_tar(t), c_tgt, t) - V(z_src(t), c_src, t)
```

This velocity difference represents the "edit direction" in the flow space. The algorithm maintains:

1. **Source trajectory**: `z_src(t) = (1-t)·x_src + t·ε` where `ε ~ N(0,1)`
2. **Target trajectory**: `z_tar(t) = z_edit + (z_src(t) - x_src)`
3. **Edit update**: `z_edit = z_edit + (t_next - t)·V_delta`

**Sources:** [acestep/pipeline_ace_step.py:683-713]()

### Implementation Details

The `flowedit_diffusion_process()` method implements the algorithm [acestep/pipeline_ace_step.py:565-767]():

#### Phase 1: Edit Interval (n_min to n_max)

During the edit interval, the algorithm alternates between source and target trajectories:

```python
# For each timestep t
for i, t in enumerate(timesteps):
    if i < n_min:
        continue  # Skip early timesteps
    
    t_i = t / 1000
    t_im1 = timesteps[i+1] / 1000 if i+1 < len(timesteps) else 0
    
    if i < n_max:
        # Average V predictions over n_avg samples
        V_delta_avg = torch.zeros_like(x_src)
        for k in range(n_avg):
            fwd_noise = randn_tensor(...)
            zt_src = (1 - t_i) * x_src + t_i * fwd_noise
            zt_tar = zt_edit + zt_src - x_src
            
            Vt_src, Vt_tar = self.calc_v(...)
            V_delta_avg += (1 / n_avg) * (Vt_tar - Vt_src)
        
        # Euler step
        zt_edit = zt_edit + (t_im1 - t_i) * V_delta_avg
```

**Sources:** [acestep/pipeline_ace_step.py:660-713]()

#### Phase 2: Regular Sampling (n_max to end)

After the edit interval, standard flow-matching sampling is performed:

```python
else:  # i >= n_max
    if i == n_max:
        # Initialize from edited latent
        fwd_noise = randn_tensor(...)
        scheduler._init_step_index(t)
        sigma = scheduler.sigmas[scheduler.step_index]
        xt_src = sigma * fwd_noise + (1.0 - sigma) * x_src
        xt_tar = zt_edit + xt_src - x_src
    
    _, Vt_tar = self.calc_v(...)
    xt_tar = xt_tar + (t_im1 - t_i) * Vt_tar
```

**Sources:** [acestep/pipeline_ace_step.py:720-764]()

#### Velocity Calculation with Guidance

The `calc_v()` method computes velocity predictions with optional APG guidance [acestep/pipeline_ace_step.py:472-563]():

```python
def calc_v(self, zt_src, zt_tar, t, 
           encoder_text_hidden_states, target_encoder_text_hidden_states,
           speaker_embds, target_speaker_embeds,
           lyric_token_ids, target_lyric_token_ids,
           guidance_scale, target_guidance_scale,
           cfg_type="apg", ...):
    
    # Source prediction
    noise_pred_src = self.ace_step_transformer(
        hidden_states=zt_src, timestep=t,
        encoder_text_hidden_states=encoder_text_hidden_states,
        speaker_embeds=speaker_embds,
        lyric_token_idx=lyric_token_ids, ...)
    
    if do_classifier_free_guidance:
        noise_pred_cond, noise_pred_uncond = noise_pred_src.chunk(2)
        noise_pred_src = apg_forward(
            pred_cond=noise_pred_cond,
            pred_uncond=noise_pred_uncond,
            guidance_scale=guidance_scale, ...)
    
    # Target prediction (similar)
    ...
    
    return noise_pred_src, noise_pred_tar
```

**Sources:** [acestep/pipeline_ace_step.py:472-563]()

### Configuration Parameters

| Parameter | Default | Description |
|-----------|---------|-------------|
| `n_min` | 0 | Start timestep for editing (fraction of total steps) [acestep/pipeline_ace_step.py:581]() |
| `n_max` | 1.0 | End timestep for editing (fraction of total steps) [acestep/pipeline_ace_step.py:582]() |
| `n_avg` | 1 | Number of noise samples to average per step [acestep/pipeline_ace_step.py:583]() |
| `guidance_scale` | 15.0 | Source condition guidance strength [acestep/pipeline_ace_step.py:584]() |
| `target_guidance_scale` | 15.0 | Target condition guidance strength [acestep/pipeline_ace_step.py:585]() |
| `infer_steps` | 60 | Total diffusion steps [acestep/pipeline_ace_step.py:586]() |
| `scheduler_type` | "euler" | Scheduler type (euler/heun/pingpong) [acestep/pipeline_ace_step.py:587]() |

**Sources:** [acestep/pipeline_ace_step.py:581-587]()

### Usage in Pipeline

FlowEdit is invoked by the `edit` task mode:

```python
# In ACEStepPipeline.__call__()
if task_type == "edit":
    src_latents, _ = self.encode_audio(src_audio_path)
    target_latents = self.flowedit_diffusion_process(
        encoder_text_hidden_states=target_text_embeddings,
        target_encoder_text_hidden_states=target_text_embeddings,
        src_latents=src_latents,
        n_min=flowedit_n_min,  # e.g., 0.0
        n_max=flowedit_n_max,  # e.g., 0.8
        n_avg=flowedit_n_avg,  # e.g., 3
        ...)
```

**Sources:** [acestep/pipeline_ace_step.py:1253-1273]()

### PingPong Scheduler Support

When `scheduler_type="pingpong"`, the algorithm uses stochastic updates instead of deterministic Euler steps:

```python
if scheduler_type != "pingpong":
    # Deterministic ODE
    zt_edit = zt_edit + (t_im1 - t_i) * V_delta_avg
else:
    # Stochastic SDE
    zt_edit_denoised = zt_edit - t_i * V_delta_avg
    noise = torch.empty_like(zt_edit).normal_(generator=...)
    prev_sample = (1 - t_im1) * zt_edit_denoised + t_im1 * noise
```

**Sources:** [acestep/pipeline_ace_step.py:710-718]()

---

## SSL Training Objectives

ACE-Step uses self-supervised learning (SSL) objectives during fine-tuning to maintain audio quality and musicality. The system incorporates two SSL models: MERT (music-specific) and mHuBERT (multilingual speech).

### SSL Architecture in Training

```mermaid
graph TB
    subgraph "Training Data"
        AUDIO["Training Audio<br/>48kHz Stereo<br/>N x 2 x T"]
        PROMPT["Text Prompts"]
        LYRICS["Lyrics + Metadata"]
    end
    
    subgraph "Conditioning Encoders - Frozen"
        TEXT_ENC["UMT5EncoderModel<br/>Text Embeddings"]
        DCAE["MusicDCAE.encode()<br/>Audio → Latents"]
    end
    
    subgraph "SSL Feature Extractors - Frozen"
        MERT_RESAMPLE["Resample 48k→24k<br/>Stereo → Mono"]
        MERT_NORM["Zero-mean Unit-variance<br/>Normalization"]
        MERT_CHUNK["Chunk to 5s segments"]
        MERT_MODEL["MERT-v1-330M<br/>AutoModel"]
        MERT_HIDDEN["Hidden States<br/>N x T_mert x 1024"]
        
        HUBERT_RESAMPLE["Resample 48k→16k<br/>Stereo → Mono"]
        HUBERT_NORM["Zero-mean Unit-variance<br/>Normalization"]
        HUBERT_CHUNK["Chunk to 30s segments"]
        HUBERT_MODEL["mHuBERT-147<br/>AutoModel"]
        HUBERT_HIDDEN["Hidden States<br/>N x T_hubert x 1024"]
    end
    
    subgraph "ACEStepTransformer - Trainable LoRA"
        TRANSFORMER["ACEStepTransformer2DModel<br/>+ LoRA Adapters"]
        NOISE_PRED["Noise Prediction Head<br/>Main Output"]
        MERT_PROJ["MERT Projection Head<br/>ssl_proj_mert<br/>N x T x 1024"]
        HUBERT_PROJ["mHuBERT Projection Head<br/>ssl_proj_mhubert<br/>N x T x 1024"]
    end
    
    subgraph "Loss Computation"
        FLOW_LOSS["Flow Matching Loss<br/>MSE(pred, target)"]
        MERT_LOSS["MERT SSL Loss<br/>MSE(mert_proj, mert_hidden)"]
        HUBERT_LOSS["mHuBERT SSL Loss<br/>MSE(hubert_proj, hubert_hidden)"]
        TOTAL_LOSS["Total Loss<br/>flow + ssl_coeff·(mert + hubert)/2"]
    end
    
    AUDIO --> DCAE
    AUDIO --> MERT_RESAMPLE
    AUDIO --> HUBERT_RESAMPLE
    PROMPT --> TEXT_ENC
    
    DCAE --> TRANSFORMER
    TEXT_ENC --> TRANSFORMER
    LYRICS --> TRANSFORMER
    
    MERT_RESAMPLE --> MERT_NORM
    MERT_NORM --> MERT_CHUNK
    MERT_CHUNK --> MERT_MODEL
    MERT_MODEL --> MERT_HIDDEN
    
    HUBERT_RESAMPLE --> HUBERT_NORM
    HUBERT_NORM --> HUBERT_CHUNK
    HUBERT_CHUNK --> HUBERT_MODEL
    HUBERT_MODEL --> HUBERT_HIDDEN
    
    TRANSFORMER --> NOISE_PRED
    TRANSFORMER --> MERT_PROJ
    TRANSFORMER --> HUBERT_PROJ
    
    NOISE_PRED --> FLOW_LOSS
    MERT_PROJ --> MERT_LOSS
    MERT_HIDDEN --> MERT_LOSS
    HUBERT_PROJ --> HUBERT_LOSS
    HUBERT_HIDDEN --> HUBERT_LOSS
    
    FLOW_LOSS --> TOTAL_LOSS
    MERT_LOSS --> TOTAL_LOSS
    HUBERT_LOSS --> TOTAL_LOSS
```

**Sources:** [trainer.py:36-143](), [trainer.py:488-600]()

### MERT SSL Processing

MERT (Music Understanding Model with Large-Scale Self-supervised Training) is a music-specific SSL model trained on 160K hours of music data.

#### MERT Feature Extraction Pipeline

The `infer_mert_ssl()` method processes audio for MERT [trainer.py:145-221]():

1. **Resampling and Mixing**: Audio is downsampled from 48kHz to 24kHz and converted from stereo to mono:
   ```python
   mert_input_wavs_mono_24k = self.resampler_mert(target_wavs.mean(dim=1))
   ```
   [trainer.py:147]()

2. **Normalization**: Each audio sample is normalized to zero-mean, unit-variance based on its actual content length (excluding padding):
   ```python
   means = torch.stack([
       mert_input_wavs_mono_24k[i, :actual_lengths_24k[i]].mean()
       for i in range(bsz)
   ])
   vars = torch.stack([...])
   mert_input_wavs_mono_24k = (mert_input_wavs_mono_24k - means.view(-1, 1)) / \
                               torch.sqrt(vars.view(-1, 1) + 1e-7)
   ```
   [trainer.py:152-166]()

3. **Chunking**: Audio is split into 5-second chunks (120,000 samples at 24kHz) to fit GPU memory:
   ```python
   chunk_size = 24000 * 5  # 5 seconds
   for start in range(0, actual_length, chunk_size):
       end = min(start + chunk_size, actual_length)
       chunk = audio[start:end]
       if len(chunk) < chunk_size:
           chunk = F.pad(chunk, (0, chunk_size - len(chunk)))
   ```
   [trainer.py:170-189]()

4. **Feature Extraction**: MERT model processes chunks and extracts hidden states with stride 320:
   ```python
   with torch.no_grad():
       mert_ssl_hidden_states = self.mert_model(all_chunks).last_hidden_state
   chunk_num_features = [(length + 319) // 320 for length in chunk_actual_lengths]
   ```
   [trainer.py:195-200]()

5. **Concatenation**: Hidden states from all chunks are concatenated back into per-audio sequences [trainer.py:209-219]().

**Sources:** [trainer.py:145-221]()

### mHuBERT SSL Processing

mHuBERT (Multilingual HuBERT) is trained on 147 languages and captures linguistic/phonetic information.

#### mHuBERT Feature Extraction Pipeline

The `infer_mhubert_ssl()` method processes audio for mHuBERT [trainer.py:223-297]():

1. **Resampling**: 48kHz stereo → 16kHz mono:
   ```python
   mhubert_input_wavs_mono_16k = self.resampler_mhubert(target_wavs.mean(dim=1))
   ```
   [trainer.py:226]()

2. **Normalization**: Same zero-mean unit-variance normalization as MERT [trainer.py:231-245]().

3. **Chunking**: Split into 30-second chunks (480,000 samples at 16kHz):
   ```python
   chunk_size = 16000 * 30  # 30 seconds
   ```
   [trainer.py:248]()

4. **Feature Extraction**: mHuBERT processes with stride 320 [trainer.py:272-277]().

5. **Concatenation**: Reconstruct full-length sequences [trainer.py:286-296]().

**Sources:** [trainer.py:223-297]()

### SSL Projection Heads

The `ACEStepTransformer2DModel` contains two projection heads that map transformer hidden states to SSL feature space:

```python
# In transformer forward()
if ssl_hidden_states is not None and len(ssl_hidden_states) > 0:
    proj_losses = []
    
    # MERT projection
    mert_target = ssl_hidden_states[0]  # List of variable-length tensors
    mert_proj = self.ssl_proj_mert(hidden_states_flatten)  # N x T x 1024
    mert_loss = compute_ssl_loss(mert_proj, mert_target)
    proj_losses.append(("mert", mert_loss))
    
    # mHuBERT projection
    if len(ssl_hidden_states) > 1:
        hubert_target = ssl_hidden_states[1]
        hubert_proj = self.ssl_proj_mhubert(hidden_states_flatten)
        hubert_loss = compute_ssl_loss(hubert_proj, hubert_target)
        proj_losses.append(("mhubert", hubert_loss))
```

The projection heads are linear layers with LayerNorm that map from the transformer's hidden dimension (e.g., 3072) to 1024 to match SSL model output dimensions.

**Sources:** [trainer.py:530-541]()

### Loss Computation

The total training loss combines flow-matching and SSL objectives [trainer.py:544-586]():

```python
# Flow matching loss (main objective)
selected_model_pred = (model_pred * mask).reshape(bsz, -1).contiguous()
selected_target = (target * mask).reshape(bsz, -1).contiguous()
loss = F.mse_loss(selected_model_pred, selected_target, reduction="none")
loss = loss.mean(1) * mask.reshape(bsz, -1).mean(1)
loss = loss.mean()

# SSL projection losses
total_proj_loss = 0.0
for k, v in proj_losses:
    total_proj_loss += v
if len(proj_losses) > 0:
    total_proj_loss = total_proj_loss / len(proj_losses)

# Combined loss
loss = loss + total_proj_loss * self.ssl_coeff
```

**Loss Components:**

| Component | Weight | Description |
|-----------|--------|-------------|
| Flow Matching Loss | 1.0 | MSE between predicted and target velocity |
| MERT SSL Loss | `ssl_coeff` | MSE between projection and MERT features |
| mHuBERT SSL Loss | `ssl_coeff` | MSE between projection and mHuBERT features |

Default `ssl_coeff = 1.0` [trainer.py:49](), giving equal weight to main and SSL objectives.

**Sources:** [trainer.py:544-586]()

### Training Configuration

SSL training is enabled only during training mode, not validation:

```python
def preprocess(self, batch, train=True):
    mert_ssl_hidden_states = None
    mhubert_ssl_hidden_states = None
    if train:
        with torch.amp.autocast(device_type="cuda", dtype=dtype):
            mert_ssl_hidden_states = self.infer_mert_ssl(target_wavs, wav_lengths)
            mhubert_ssl_hidden_states = self.infer_mhubert_ssl(target_wavs, wav_lengths)
```

[trainer.py:326-332]()

The SSL models are loaded as frozen (`.eval()`, `requires_grad_(False)`) at initialization:

```python
self.mert_model = AutoModel.from_pretrained(
    "m-a-p/MERT-v1-330M", trust_remote_code=True
).eval()
self.mert_model.requires_grad_(False)

self.hubert_model = AutoModel.from_pretrained(
    "utter-project/mHuBERT-147"
).eval()
self.hubert_model.requires_grad_(False)
```

[trainer.py:100-134]()

**Sources:** [trainer.py:95-143](), [trainer.py:316-405]()

### Memory Optimization

SSL feature extraction uses chunking to avoid OOM errors on long audio:

- **MERT**: 5-second chunks → ~375 features per chunk (120k samples / 320 stride) [trainer.py:170]()
- **mHuBERT**: 30-second chunks → ~1500 features per chunk (480k samples / 320 stride) [trainer.py:248]()

For a 3-minute audio (180 seconds):
- MERT: 36 chunks × 375 features = 13,500 features
- mHuBERT: 6 chunks × 1500 features = 9,000 features

The chunking strategy balances GPU memory constraints with computational efficiency.

**Sources:** [trainer.py:170-189](), [trainer.py:248-266]()

---

