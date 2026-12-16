<!-- source: DeepWiki mcp.deepwiki.com · repo Wan-Video/Wan2.2 · page 9 Utilities and Support Systems · fetched 2026-11-19 -->

# Utilities and Helper Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [wan/utils/utils.py](wan/utils/utils.py)

</details>



This page documents the utility functions and helper modules that support the core Wan2.2 video generation system. These utilities handle common tasks including video/audio file I/O, tensor manipulation, positional embeddings, resolution calculations, and external dependency management. For information about the core model architecture, see [WanModel Diffusion Backbone](#5.3). For the main generation pipeline that orchestrates these utilities, see [Generation Pipeline](#5.1).

## Overview of Utility Categories

The Wan2.2 codebase provides utilities organized into several functional categories:

| Category | Primary File | Purpose |
|----------|--------------|---------|
| Video/Audio I/O | `wan/utils/utils.py` | Saving videos, merging audio tracks, image export |
| Tensor Operations | `wan/utils/utils.py` | Mask generation, resolution calculations |
| Positional Embeddings | `wan/modules/model.py` | Sinusoidal embeddings, RoPE parameters and application |
| File Operations | `wan/utils/utils.py` | Random filename generation, path handling |
| External Dependencies | `wan/utils/utils.py` | CosyVoice repository/model downloading |
| Type Conversion | `wan/utils/utils.py` | String to boolean conversion for CLI arguments |

Sources: [wan/utils/utils.py:1-239](), [wan/modules/model.py:1-547]()

## Video and Audio I/O Utilities

### Video Saving Pipeline

```mermaid
graph TB
    subgraph "Tensor to Video Conversion Flow"
        GenTensor["Generated Video Tensor<br/>(B, C, F, H, W)<br/>value_range: (-1, 1)"]
        Clamp["tensor.clamp()<br/>Clamp to value_range"]
        MakeGrid["torchvision.utils.make_grid()<br/>Arrange batch with nrow"]
        Stack["torch.stack()<br/>Stack frames along dim=1"]
        Permute["tensor.permute(1,2,3,0)<br/>Rearrange to (F, H, W, C)"]
        TypeConvert["(tensor * 255).type(torch.uint8)<br/>Convert to uint8"]
        Writer["imageio.get_writer()<br/>codec='libx264', quality=8"]
        WriteFrames["writer.append_data(frame)<br/>Write each frame"]
        Output["MP4 file output"]
    end
    
    GenTensor --> Clamp
    Clamp --> MakeGrid
    MakeGrid --> Stack
    Stack --> Permute
    Permute --> TypeConvert
    TypeConvert --> Writer
    Writer --> WriteFrames
    WriteFrames --> Output
    
    style GenTensor fill:#f9f9f9
    style Output fill:#f9f9f9
```

**Diagram: save_video() Processing Pipeline**

The `save_video()` function at [wan/utils/utils.py:90-121]() converts PyTorch tensors to MP4 video files. Key parameters:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `tensor` | Tensor | Required | Video tensor with shape `(B, C, F, H, W)` |
| `save_file` | str | None | Output path; if None, saves to `/tmp` with random name |
| `fps` | int | 30 | Frame rate for output video |
| `suffix` | str | '.mp4' | File extension |
| `nrow` | int | 8 | Number of videos per row in grid layout |
| `normalize` | bool | True | Whether to normalize tensor values |
| `value_range` | tuple | (-1, 1) | Expected range of input tensor values |

Sources: [wan/utils/utils.py:90-121]()

### Audio Merging

The `merge_video_audio()` function at [wan/utils/utils.py:26-88]() uses FFmpeg to combine video and audio streams. This is critical for the S2V (Speech-to-Video) pipeline.

```mermaid
graph LR
    subgraph "FFmpeg Audio Merge Process"
        VideoInput["Video File<br/>(Silent)"]
        AudioInput["Audio File<br/>(WAV/MP3)"]
        FFmpegCmd["ffmpeg command:<br/>-c:v copy<br/>-c:a aac -b:a 192k<br/>-shortest"]
        TempOut["Temporary Output<br/>base_temp.mp4"]
        MoveFile["shutil.move()<br/>Replace original"]
        FinalOut["Final Video<br/>(With Audio)"]
    end
    
    VideoInput --> FFmpegCmd
    AudioInput --> FFmpegCmd
    FFmpegCmd --> TempOut
    TempOut --> MoveFile
    MoveFile --> FinalOut
```

**Diagram: merge_video_audio() FFmpeg Workflow**

The function uses the `-shortest` flag to ensure the output duration matches the shorter of video or audio duration. Video stream is copied without re-encoding (`-c:v copy`) for performance, while audio is encoded to AAC format at 192kbps.

Sources: [wan/utils/utils.py:26-88]()

### Image Export

The `save_image()` function at [wan/utils/utils.py:123-142]() provides a simpler interface for saving single images or image batches:

```python
# Function signature:
save_image(tensor, save_file, nrow=8, normalize=True, value_range=(-1, 1))
```

It validates file extensions and defaults to PNG if an unsupported format is provided. Supported formats: `.jpg`, `.jpeg`, `.png`, `.tiff`, `.gif`, `.webp`.

Sources: [wan/utils/utils.py:123-142]()

## Tensor Manipulation Utilities

### Resolution Calculation

The `best_output_size()` function at [wan/utils/utils.py:202-225]() computes optimal output dimensions that respect aspect ratio while staying within area constraints:

```mermaid
graph TB
    subgraph "Resolution Optimization Algorithm"
        Input["Input: w, h, dw, dh, expected_area"]
        CalcRatio["ratio = w / h"]
        FloatSize["ow = sqrt(expected_area * ratio)<br/>oh = expected_area / ow"]
        
        Branch{"Try both approaches"}
        
        subgraph "Width-First Approach"
            W1["ow1 = floor(ow / dw) * dw"]
            H1["oh1 = floor(expected_area/ow1 / dh) * dh"]
            R1["ratio1 = ow1 / oh1"]
        end
        
        subgraph "Height-First Approach"
            H2["oh2 = floor(oh / dh) * dh"]
            W2["ow2 = floor(expected_area/oh2 / dw) * dw"]
            R2["ratio2 = ow2 / oh2"]
        end
        
        Compare["Compare ratio differences:<br/>max(ratio/ratio1, ratio1/ratio)<br/>vs<br/>max(ratio/ratio2, ratio2/ratio)"]
        SelectBest["Return dimensions<br/>with smaller difference"]
    end
    
    Input --> CalcRatio
    CalcRatio --> FloatSize
    FloatSize --> Branch
    Branch --> W1
    W1 --> H1
    H1 --> R1
    Branch --> H2
    H2 --> W2
    W2 --> R2
    R1 --> Compare
    R2 --> Compare
    Compare --> SelectBest
```

**Diagram: best_output_size() Resolution Selection Logic**

Parameters:
- `w`, `h`: Input width and height
- `dw`, `dh`: Divisibility requirements (e.g., 16, 32)
- `expected_area`: Maximum area constraint

The function ensures output dimensions are divisible by `dw` and `dh` (required for VAE processing) while maintaining aspect ratio as closely as possible.

Sources: [wan/utils/utils.py:202-225]()

### Mask Generation

The `masks_like()` function at [wan/utils/utils.py:172-199]() creates conditional masks for classifier-free guidance:

```python
def masks_like(tensor, zero=False, generator=None, p=0.2):
    # Returns two mask lists: out1 (scaling masks), out2 (zero masks)
```

| Parameter | Purpose |
|-----------|---------|
| `tensor` | List of tensors to create masks for |
| `zero` | If True, applies conditional zeroing with probability `p` |
| `generator` | Random generator for reproducible mask creation |
| `p` | Probability of zeroing first element (default 0.2) |

When `zero=True` and a generator is provided, the function randomly zeros the first element with probability `p`, replacing it with values sampled from `exp(Normal(-3.5, 0.5))`. This supports dropout-based conditioning during training.

Sources: [wan/utils/utils.py:172-199]()

## Positional Embedding Utilities

### Sinusoidal Embeddings

```mermaid
graph LR
    subgraph "Sinusoidal Embedding Generation"
        Timestep["Timestep t<br/>(scalar or vector)"]
        OuterProd["torch.outer(position, frequencies)<br/>frequencies = 10000^(-i/dim)"]
        CosSin["Concatenate:<br/>[cos(sinusoid), sin(sinusoid)]"]
        Output["Embedding<br/>shape: (B, dim)"]
    end
    
    Timestep --> OuterProd
    OuterProd --> CosSin
    CosSin --> Output
    
    style Timestep fill:#f9f9f9
    style Output fill:#f9f9f9
```

**Diagram: sinusoidal_embedding_1d() Computation**

The `sinusoidal_embedding_1d()` function at [wan/modules/model.py:14-24]() generates positional embeddings for diffusion timesteps:

```python
def sinusoidal_embedding_1d(dim, position):
    # dim must be even
    # Returns shape: (len(position), dim)
```

This is used in [wan/modules/model.py:466]() within `WanModel.forward()` to encode timesteps before passing them to the time embedding MLP.

Sources: [wan/modules/model.py:14-24](), [wan/modules/model.py:460-469]()

### Rotary Position Embeddings (RoPE)

RoPE provides position-aware attention by applying rotation matrices to query and key embeddings.

#### RoPE Parameter Generation

```mermaid
graph TB
    subgraph "rope_params() Computation"
        Input["max_seq_len, dim, theta=10000"]
        Freqs["freqs = outer(arange(max_seq_len),<br/>1 / (theta^(arange(0,dim,2)/dim)))"]
        Polar["torch.polar(ones, freqs)<br/>Convert to complex exponentials"]
        Output["Complex frequency tensor<br/>shape: (max_seq_len, dim/2)"]
    end
    
    Input --> Freqs
    Freqs --> Polar
    Polar --> Output
```

**Diagram: rope_params() Frequency Generation**

The `rope_params()` function at [wan/modules/model.py:27-35]() precomputes rotation frequencies. These are stored as a buffer in `WanModel` at [wan/modules/model.py:400-405]():

```python
self.freqs = torch.cat([
    rope_params(1024, d - 4 * (d // 6)),  # Temporal dimension
    rope_params(1024, 2 * (d // 6)),       # Height dimension
    rope_params(1024, 2 * (d // 6))        # Width dimension
], dim=1)
```

Sources: [wan/modules/model.py:27-35](), [wan/modules/model.py:400-405]()

#### RoPE Application

```mermaid
graph TB
    subgraph "rope_apply() Multi-Dimensional Rotation"
        InputQ["Query/Key Tensor<br/>(B, seq_len, num_heads, head_dim)"]
        GridSize["grid_sizes: (F, H, W)<br/>for each batch element"]
        SplitFreqs["Split freqs into:<br/>temporal, height, width"]
        
        Loop["For each sample in batch:"]
        Reshape["Reshape to complex:<br/>(seq_len, num_heads, head_dim/2)"]
        ExpandFreqs["Expand freqs to<br/>(F, H, W, head_dim/2)"]
        Multiply["Complex multiplication:<br/>x_i * freqs_i"]
        ViewReal["Convert back to real:<br/>(seq_len, num_heads, head_dim)"]
        
        Stack["Stack all samples"]
        OutputQK["Rotated Q/K<br/>with positional info"]
    end
    
    InputQ --> GridSize
    GridSize --> SplitFreqs
    SplitFreqs --> Loop
    Loop --> Reshape
    Reshape --> ExpandFreqs
    ExpandFreqs --> Multiply
    Multiply --> ViewReal
    ViewReal --> Stack
    Stack --> OutputQK
```

**Diagram: rope_apply() 3D Position Encoding**

The `rope_apply()` function at [wan/modules/model.py:38-66]() applies rotations separately for temporal (F), height (H), and width (W) dimensions. The frequency tensor is split at [wan/modules/model.py:43]() into three components:

```python
freqs = freqs.split([c - 2 * (c // 3), c // 3, c // 3], dim=1)
# Component allocation: ~33% temporal, ~33% height, ~33% width
```

Each component is expanded to match the spatial-temporal grid and applied via complex multiplication at [wan/modules/model.py:61]().

Sources: [wan/modules/model.py:38-66]()

## File and Path Utilities

### Random Filename Generation

```python
def rand_name(length=8, suffix=''):
    # Generates hex string from random bytes
    # Returns: '{hex_string}{suffix}'
```

The `rand_name()` function at [wan/utils/utils.py:17-23]() generates unique filenames using `os.urandom()` for cryptographically secure randomness. Used by `save_video()` when no explicit path is provided.

**Usage in save_video():**
```python
cache_file = osp.join('/tmp', rand_name(suffix=suffix)) if save_file is None else save_file
```

Sources: [wan/utils/utils.py:17-23](), [wan/utils/utils.py:98-99]()

## Type Conversion Utilities

### String to Boolean

The `str2bool()` function at [wan/utils/utils.py:145-169]() provides robust string-to-boolean conversion for command-line arguments:

| Input Values | Output | Notes |
|--------------|--------|-------|
| `'yes'`, `'true'`, `'t'`, `'y'`, `'1'` | `True` | Case-insensitive |
| `'no'`, `'false'`, `'f'`, `'n'`, `'0'` | `False` | Case-insensitive |
| Other strings | Error | Raises `argparse.ArgumentTypeError` |
| `bool` type | Passthrough | Returns input unchanged |

**CLI Integration Example:**
```python
parser.add_argument('--some_flag', type=str2bool, default=True)
# Accepts: --some_flag=yes, --some_flag=false, etc.
```

This is used throughout `generate.py` for boolean CLI arguments like `--use_prompt_extend`, `--t5_fsdp`, `--offload_model`, etc.

Sources: [wan/utils/utils.py:145-169]()

## External Dependency Management

### CosyVoice Integration Utilities

For S2V (Speech-to-Video) tasks, two utilities manage CosyVoice dependencies:

```mermaid
graph TB
    subgraph "CosyVoice Setup Functions"
        CheckRepo{"CosyVoice<br/>repository exists?"}
        DownloadRepo["download_cosyvoice_repo()<br/>git.Repo.clone_from()<br/>--recursive flag"]
        
        CheckModel{"CosyVoice<br/>model downloaded?"}
        DownloadModel["download_cosyvoice_model()<br/>modelscope.snapshot_download()"]
        
        Ready["CosyVoice Ready<br/>for TTS generation"]
    end
    
    CheckRepo -->|No| DownloadRepo
    CheckRepo -->|Yes| CheckModel
    DownloadRepo --> CheckModel
    CheckModel -->|No| DownloadModel
    CheckModel -->|Yes| Ready
    DownloadModel --> Ready
```

**Diagram: CosyVoice Dependency Resolution**

#### Repository Cloning

```python
def download_cosyvoice_repo(repo_path):
    # Clones https://github.com/FunAudioLLM/CosyVoice.git
    # Uses --recursive to fetch submodules
```

Located at [wan/utils/utils.py:228-233](). Requires `GitPython` package (`pip install GitPython`).

#### Model Download

```python
def download_cosyvoice_model(model_name, model_path):
    # Downloads from ModelScope: 'iic/{model_name}'
    # Saves to local_dir=model_path
```

Located at [wan/utils/utils.py:236-238](). Uses ModelScope's `snapshot_download()` API to fetch pretrained TTS models.

Sources: [wan/utils/utils.py:228-238]()

## Utility Function Reference

### Complete Function Inventory

| Function | Module | Purpose | Key Parameters |
|----------|--------|---------|----------------|
| `save_video()` | `wan.utils.utils` | Save tensor as MP4 video | `tensor`, `fps`, `value_range` |
| `save_image()` | `wan.utils.utils` | Save tensor as image file | `tensor`, `save_file`, `nrow` |
| `merge_video_audio()` | `wan.utils.utils` | Merge video and audio with FFmpeg | `video_path`, `audio_path` |
| `rand_name()` | `wan.utils.utils` | Generate random filename | `length`, `suffix` |
| `str2bool()` | `wan.utils.utils` | Convert string to boolean | `v` (string input) |
| `masks_like()` | `wan.utils.utils` | Create conditional masks | `tensor`, `zero`, `generator`, `p` |
| `best_output_size()` | `wan.utils.utils` | Calculate optimal dimensions | `w`, `h`, `dw`, `dh`, `expected_area` |
| `download_cosyvoice_repo()` | `wan.utils.utils` | Clone CosyVoice repository | `repo_path` |
| `download_cosyvoice_model()` | `wan.utils.utils` | Download CosyVoice models | `model_name`, `model_path` |
| `sinusoidal_embedding_1d()` | `wan.modules.model` | Generate sinusoidal positional embeddings | `dim`, `position` |
| `rope_params()` | `wan.modules.model` | Compute RoPE frequency parameters | `max_seq_len`, `dim`, `theta` |
| `rope_apply()` | `wan.modules.model` | Apply RoPE to query/key tensors | `x`, `grid_sizes`, `freqs` |

Sources: [wan/utils/utils.py:1-239](), [wan/modules/model.py:1-547]()

## Integration with Core Pipelines

```mermaid
graph TB
    subgraph "generate.py Execution Flow"
        CLI["Command Line Interface"]
        PipelineGen["Pipeline.generate()<br/>Returns tensor"]
        SaveVideo["save_video(tensor)<br/>wan/utils/utils.py"]
        CheckS2V{"task == 's2v'?"}
        MergeAudio["merge_video_audio()<br/>wan/utils/utils.py"]
        Complete["Video Generation Complete"]
    end
    
    subgraph "WanModel Forward Pass"
        ModelInput["Model Input"]
        TimeEmbed["sinusoidal_embedding_1d()<br/>wan/modules/model.py"]
        SelfAttn["WanSelfAttention"]
        ApplyRoPE["rope_apply()<br/>wan/modules/model.py"]
        Unpatchify["unpatchify() output"]
    end
    
    subgraph "Resolution Calculation"
        InputRes["User specified<br/>width × height"]
        CalcBest["best_output_size()<br/>wan/utils/utils.py"]
        FinalRes["VAE-compatible<br/>dimensions"]
    end
    
    CLI --> PipelineGen
    PipelineGen --> SaveVideo
    SaveVideo --> CheckS2V
    CheckS2V -->|Yes| MergeAudio
    CheckS2V -->|No| Complete
    MergeAudio --> Complete
    
    ModelInput --> TimeEmbed
    TimeEmbed --> SelfAttn
    SelfAttn --> ApplyRoPE
    ApplyRoPE --> Unpatchify
    
    InputRes --> CalcBest
    CalcBest --> FinalRes
    FinalRes -.constraints.-> ModelInput
```

**Diagram: Utility Functions in Generation Pipeline Context**

This diagram shows how utilities are invoked during the generation process:

1. **Video I/O**: `save_video()` is called after generation completes; `merge_video_audio()` is conditionally applied for S2V tasks
2. **Positional Embeddings**: `sinusoidal_embedding_1d()` and `rope_apply()` are used within the model's forward pass for temporal and spatial position encoding
3. **Resolution Handling**: `best_output_size()` preprocesses user-specified dimensions to ensure VAE compatibility

Sources: [wan/utils/utils.py:90-121](), [wan/utils/utils.py:26-88](), [wan/modules/model.py:14-24](), [wan/modules/model.py:38-66](), [wan/utils/utils.py:202-225]()

---

