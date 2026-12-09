<!-- source: DeepWiki mcp.deepwiki.com · repo yxlllc/DDSP-SVC · page 4 Inference Systems · fetched 2026-12-09 -->

# Inference Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [batch_infer.py](batch_infer.py)
- [gui.py](gui.py)
- [gui_diff.py](gui_diff.py)
- [gui_locale.py](gui_locale.py)
- [main.py](main.py)
- [main_diff.py](main_diff.py)

</details>



This page documents the various inference systems available in DDSP-SVC for voice conversion. The inference systems are responsible for taking trained models and using them to convert voice characteristics in audio files. For information about model architectures, see [Model Architectures](#2), and for training these models, see [Training Pipeline](#3).

## Overview of Inference Systems

DDSP-SVC provides multiple methods for voice conversion inference, each designed for different use cases:

1. **Command-line Inference** - For processing single audio files with precise control
2. **Batch Processing** - For converting multiple audio files efficiently
3. **Real-time GUI Applications** - For interactive, low-latency voice conversion
4. **API-based Inference** - For integration with other applications

```mermaid
flowchart TD
    A["Trained Models"] --> B["Inference Systems"]
    
    B --> C1["Command-line Inference"]
    B --> C2["Batch Processing"]
    B --> C3["Real-time GUI"]
    B --> C4["API-based Inference"]
    
    C1 --> D1["main.py (DDSP)"]
    C1 --> D2["main_diff.py (Diffusion)"]
    C1 --> D3["main_reflow.py (Rectified Flow)"]
    
    C2 --> E["batch_infer.py"]
    
    C3 --> F1["gui.py (DDSP)"]
    C3 --> F2["gui_diff.py (Diffusion)"]
    
    C4 --> G["flask_api.py"]
```

Sources: [main.py](), [main_diff.py](), [batch_infer.py](), [gui.py](), [gui_diff.py]()

## Common Inference Process

Despite the different interfaces, all inference systems share a common core process:

```mermaid
flowchart LR
    A["Input Audio"] --> B["Feature Extraction"]
    B --> C1["F0 (Pitch) Extraction"]
    B --> C2["Volume Extraction"]
    B --> C3["Unit Encoding"]
    
    C1 --> D["Model Inference"]
    C2 --> D
    C3 --> D
    
    D --> E1["Direct Output"]
    D --> E2["Enhancement (optional)"]
    
    E1 --> F["Output Audio"]
    E2 --> F
    
    G["Speaker ID/Mix"] --> D
    H["Key Change"] --> C1
```

Sources: [main.py:166-170](), [gui.py:90-147](), [gui_diff.py:90-154]()

## Command-line Inference

Command-line tools provide flexible, non-interactive voice conversion for single audio files.

### DDSP Model Inference

The `main.py` script handles voice conversion using DDSP models:

```
python main.py -m <model_path> -i <input_audio> -o <output_audio> [options]
```

Key parameters:
- `-m, --model_path`: Path to the DDSP model file
- `-i, --input`: Input audio file path
- `-o, --output`: Output audio file path
- `-id, --spk_id`: Speaker ID (default: 1)
- `-k, --key`: Pitch adjustment in semitones
- `-e, --enhance`: Whether to use vocoder-based enhancement (true/false)
- `-pe, --pitch_extractor`: Pitch extraction method (parselmouth, dio, harvest, crepe, fcpe, rmvpe)

Sources: [main.py:17-120]()

### Diffusion Model Inference

The `main_diff.py` script handles voice conversion using diffusion models:

```
python main_diff.py -diff <diff_ckpt> -i <input_audio> -o <output_audio> [options]
```

Additional parameters:
- `-diff, --diff_ckpt`: Path to the diffusion model checkpoint
- `-ddsp, --ddsp_ckpt`: Optional DDSP model for shallow diffusion
- `-speedup`: Diffusion acceleration factor
- `-method`: Sampling method (ddim, pndm, dpm-solver, unipc)
- `-kstep`: Shallow diffusion steps

Sources: [main_diff.py:29-164]()

## Batch Processing

The `batch_infer.py` script processes multiple audio files in a directory:

```
python batch_infer.py -diff <diff_ckpt> -i <input_dir> -o <output_dir> [options]
```

Key features:
- Processes all audio files in a directory
- Supports file extension filtering
- Preserves directory structure
- Same conversion options as command-line tools

```mermaid
flowchart TD
    A["Input Directory"] --> B["File Discovery"]
    B --> C["Filter by Extension"]
    C --> D["Process Each File"]
    D --> E["Feature Extraction"]
    E --> F["Model Inference"]
    F --> G["Save to Output Directory"]
```

Sources: [batch_infer.py:20-68](), [batch_infer.py:231-424]()

## Real-time Inference with GUI

The GUI applications provide real-time voice conversion with immediate feedback:

### DDSP GUI (`gui.py`)

Provides real-time conversion using DDSP models with configurable parameters:
- Speaker ID and mixing capabilities
- Audio device selection
- Pitch adjustment
- Response threshold
- Various performance settings

### Diffusion GUI (`gui_diff.py`)

Extends the DDSP GUI with diffusion model capabilities:
- Diffusion acceleration settings
- Sampling method selection
- Shallow diffusion options

```mermaid
flowchart TD
    A["Audio Input Stream"] --> B["Audio Buffer"]
    B --> C["Feature Extraction"]
    C --> D1["F0 Extraction"]
    C --> D2["Volume Extraction"]
    C --> D3["Unit Encoding"]
    
    D1 --> E["Model Inference"]
    D2 --> E
    D3 --> E
    
    E --> F["Audio Concatenation"]
    F --> G["SOLA Processing"]
    G --> H["Crossfading"]
    H --> I["Audio Output Stream"]
    
    J["GUI Controls"] --> K["Parameter Updates"]
    K --> C
    K --> E
```

Sources: [gui.py:34-185](), [gui.py:393-460](), [gui_diff.py:37-147](), [gui_diff.py:437-507]()

### Real-time Processing Techniques

The real-time GUIs employ several advanced techniques for smooth audio processing:

1. **Buffering**: Maintains a buffer of audio longer than the processing block to provide context
   ```python
   self.input_wav = np.zeros(self.input_frame, dtype='float32')
   self.input_wav[:] = np.roll(self.input_wav, -self.block_frame)
   self.input_wav[-self.block_frame:] = librosa.to_mono(indata.T)
   ```

2. **SOLA (Synchronous Overlap-Add)**: Aligns audio segments for natural concatenation
   ```python
   conv_input = temp_wav[None, None, : self.crossfade_frame + self.sola_search_frame]
   cor_nom = F.conv1d(conv_input, self.sola_buffer[None, None, :])
   cor_den = torch.sqrt(F.conv1d(conv_input ** 2, torch.ones(1, 1, self.crossfade_frame, device=self.device)) + 1e-8)
   sola_shift = torch.argmax(cor_nom[0, 0] / cor_den[0, 0])
   ```

3. **Crossfading**: Smooths transitions between audio blocks
   ```python
   temp_wav[: self.crossfade_frame] *= self.fade_in_window
   temp_wav[: self.crossfade_frame] += self.sola_buffer * self.fade_out_window
   ```

4. **Phase Vocoder**: Optional enhancement for better quality at block boundaries
   ```python
   if self.config.use_phase_vocoder:
       temp_wav[: self.crossfade_frame] = phase_vocoder(
           self.sola_buffer,
           temp_wav[: self.crossfade_frame],
           self.fade_out_window,
           self.fade_in_window)
   ```

Sources: [gui.py:15-32](), [gui.py:393-460](), [gui_diff.py:17-34](), [gui_diff.py:437-507]()

## Key Components in Inference Systems

### SvcDDSP Class

Both GUI applications use an inference class that handles model loading and inference:
- `SvcDDSP` in gui.py for DDSP models
- `SvcDDSP` in gui_diff.py for diffusion models

These classes manage:
- Model loading and updates
- Feature extraction (F0, volume, units)
- Audio conversion
- Enhancement (if enabled)

Sources: [gui.py:35-147](), [gui_diff.py:37-154]()

### GUI Class

The GUI class manages:
- Interface components and events
- Audio device configuration
- Audio stream handling
- Configuration saving/loading

Sources: [gui.py:185-492](), [gui_diff.py:194-538]()

### Feature Extractors

Three key feature extractors are used across all inference systems:

1. **F0_Extractor**: Extracts pitch information, with multiple algorithms:
   - parselmouth, dio, harvest, crepe, rmvpe, fcpe

2. **Volume_Extractor**: Extracts volume envelope to maintain dynamics

3. **Units_Encoder**: Extracts content features using:
   - ContentVec, HubertSoft, or other encoders

Sources: [main.py:187-194](), [gui.py:100-123](), [gui_diff.py:112-135]()

## Performance Considerations

### Audio Segmentation

For long audio files, the command-line tools segment the audio to manage memory usage:

```python
segments = split(audio, sample_rate, hop_size)
print('Cut the input audio into ' + str(len(segments)) + ' slices')
with torch.no_grad():
    for segment in tqdm(segments):
        # Process each segment...
```

Sources: [main.py:346-348](), [main_diff.py:346-348]()

### Caching

Pitch extraction results are cached to improve performance:

```python
cache_file_path = os.path.join(cache_dir_path, f"{cmd.pitch_extractor}_{hop_size}_{cmd.f0_min}_{cmd.f0_max}_{md5_hash}.npy")
is_cache_available = os.path.exists(cache_file_path)
if is_cache_available:
    # f0 cache load
    print('Loading pitch curves for input audio from cache directory...')
    f0 = np.load(cache_file_path, allow_pickle=False)
```

Sources: [main.py:177-184](), [main_diff.py:221-228](), [batch_infer.py:245-253]()

### Diffusion Acceleration

Diffusion models provide acceleration options:
- Sampling methods: DDIM, PNDM, DPM-Solver, and UniPC
- Speedup factor control
- Shallow diffusion to reduce steps

Sources: [main_diff.py:290-323](), [batch_infer.py:305-341]()

## Configuration and Customization

All inference systems provide extensive customization options:

| Parameter Category | Description | Example Parameters |
|-------------------|-------------|-------------------|
| Model Selection | Choose which model to use | model_path, ddsp_ckpt, diff_ckpt |
| Audio Processing | Control audio processing parameters | samplerate, block_time, crossfade_time |
| Voice Characteristics | Adjust voice properties | spk_id, key, formant_shift_key |
| Algorithm Selection | Choose algorithms for different tasks | pitch_extractor, method |
| Enhancement | Control audio enhancement | enhance, enhancer_adaptive_key |
| Performance | Tune performance settings | speedup, k_step |

The GUI applications provide a comprehensive interface for these parameters, while command-line tools use arguments for the same functionality.

Sources: [main.py:17-120](), [main_diff.py:29-164](), [batch_infer.py:84-228](), [gui.py:150-183](), [gui_diff.py:156-183]()

## Conclusion

DDSP-SVC offers a comprehensive suite of inference systems for different use cases, from batch processing to real-time conversion. The systems share common functionality while providing specialized features for specific needs. For more details on specific inference methods, see the following pages:

- [Command-line Inference](#4.1)
- [Real-time Inference with GUI](#4.2)
- [API-based Inference](#4.3)

---

