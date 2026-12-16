<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/frame-interpolation · page 3 Command-line Interfaces · fetched 2026-11-24 -->

# Command-line Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [cog.yaml](cog.yaml)
- [eval/interpolator_cli.py](eval/interpolator_cli.py)
- [eval/interpolator_test.py](eval/interpolator_test.py)
- [predict.py](predict.py)

</details>



This document provides a comprehensive guide to the command-line interfaces available in the FILM (Frame Interpolation for Large Motion) system. These interfaces allow users to perform frame interpolation tasks through simple command-line calls. For information about the core interpolation engine implementation, see [Interpolation Engine](#4).

## Overview of CLI Tools

The FILM system provides several command-line interfaces for different interpolation tasks:

```mermaid
flowchart TB
    subgraph "Command-line Interfaces"
        A["eval.interpolator_test"] --> |"Single frame\ninterpolation"| D["Single output frame"]
        B["eval.interpolator_cli"] --> |"Multiple frame\ninterpolation"| E["Multiple output frames"]
        B --> |"Optional"| F["Output video"]
        C["predict.py (Cog)"] --> |"Web interface"| D
        C --> |"Web interface"| F
    end
    
    subgraph "Core Components"
        G["Interpolator Class"]
    end
    
    A --> G
    B --> G
    C --> G
```

Sources: [eval/interpolator_test.py:15-25](), [eval/interpolator_cli.py:15-57](), [predict.py:14-44]()

## Key Command-line Tools

The FILM system offers three primary interfaces for frame interpolation:

| Interface | Purpose | Primary Use Case |
|-----------|---------|------------------|
| `eval.interpolator_test` | Single frame interpolation | Generating one intermediate frame between two input frames |
| `eval.interpolator_cli` | Multiple frame interpolation | Processing multiple directories with frame pairs to generate sequences |
| `predict.py` (Cog interface) | Web-based interpolation | Online demos and web service deployment |

Sources: [eval/interpolator_test.py](), [eval/interpolator_cli.py](), [predict.py]()

## Single Frame Interpolation

The `eval.interpolator_test` script provides a simple interface for interpolating a single frame between two input images.

### Usage

```
python3 -m eval.interpolator_test \
  --frame1 <filepath of the first frame> \
  --frame2 <filepath of the second frame> \
  --model_path <filepath of the TF2 saved model> \
  [--output_frame <output filepath>] \
  [--align <alignment value>] \
  [--block_height <number of patches in height>] \
  [--block_width <number of patches in width>]
```

### Parameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| `--frame1` | First input frame filepath | Required |
| `--frame2` | Second input frame filepath | Required |
| `--model_path` | Path to the TensorFlow saved model | Required |
| `--output_frame` | Output filepath for interpolated frame | `<directory of frame1>/output_frame.png` |
| `--align` | Padding to make input size divisible by this value | 64 |
| `--block_height` | Number of patches along height | 1 |
| `--block_width` | Number of patches along width | 1 |

### Process Flow

```mermaid
sequenceDiagram
    participant "User" as U
    participant "interpolator_test.py" as IT
    participant "Interpolator Class" as IC
    participant "TensorFlow Model" as TF
    participant "Filesystem" as FS
    
    U->>IT: "Run with frame1, frame2, model_path"
    IT->>IC: "Create interpolator instance"
    IC->>TF: "Load model from model_path"
    IT->>FS: "Read frame1"
    IT->>FS: "Read frame2"
    IT->>IC: "Call interpolate(frame1, frame2, t=0.5)"
    IC->>TF: "Forward pass through model"
    TF-->>IC: "Return interpolated frame"
    IC-->>IT: "Return interpolated frame"
    IT->>FS: "Write output_frame.png"
    IT-->>U: "Interpolation complete"
```

Sources: [eval/interpolator_test.py:73-99]()

## Multiple Frame Interpolation

The `eval.interpolator_cli` script provides an interface for batch processing of multiple directories containing frame pairs, with the ability to generate many intermediate frames and optionally create videos.

### Usage

```
python3 -m eval.interpolator_cli \
  --pattern "<root directory of eval>/*" \
  --model_path <filepath of the TF2 saved model> \
  [--times_to_interpolate <number of recursive interpolations>] \
  [--fps <frames per second for output video>] \
  [--align <alignment value>] \
  [--block_height <number of patches in height>] \
  [--block_width <number of patches in width>] \
  [--output_video]
```

### Parameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| `--pattern` | Glob pattern to locate directories with input frames | Required |
| `--model_path` | Path to the TensorFlow saved model | Required |
| `--times_to_interpolate` | Number of times to run recursive interpolation | 5 |
| `--fps` | Frames per second for output video | 30 |
| `--align` | Padding to make input size divisible by this value | 64 |
| `--block_height` | Number of patches along height | 1 |
| `--block_width` | Number of patches along width | 1 |
| `--output_video` | Whether to create a video from interpolated frames | False |

### Directory Structure

The CLI tool expects a specific directory structure and will produce output in a defined format:

**Input structure:**
```
<root directory>/01/frame1.png
                   frame2.png
<root directory>/02/frame1.png
                   frame2.png
...
```

**Output structure:**
```
<root directory>/01/interpolated_frames/frame_000.png
                                       frame_001.png
                                       ...
                   interpolated.mp4 (if --output_video is set)
<root directory>/02/interpolated_frames/frame_000.png
                                       frame_001.png
                                       ...
                   interpolated.mp4 (if --output_video is set)
...
```

### Process Flow

```mermaid
flowchart TD
    A["User Input\n--pattern, --model_path, etc."] --> B["interpolator_cli.py"]
    B --> C["Find directories matching pattern"]
    C --> D["Apache Beam Pipeline"]
    
    D --> |"For each directory"| E["ProcessDirectory"]
    
    subgraph "ProcessDirectory DoFn"
        E --> F["Create Interpolator instance"]
        F --> G["Find input frames"]
        G --> H["interpolate_recursively_from_files"]
        H --> I["Write output frames"]
        I --> J["Create video (optional)"]
    end
    
    H --> |"Uses"| K["Interpolator.interpolate"]
    
    K --> |"For each frame pair"| L["Generate intermediate frames"]
    
    J --> M["Output: interpolated.mp4"]
    I --> N["Output: frame_*.png files"]
```

Sources: [eval/interpolator_cli.py:152-178](), [eval/interpolator_cli.py:180-193]()

## Recursive Interpolation

Both command-line tools use recursive interpolation to generate multiple intermediate frames between two input frames. This is controlled by the `--times_to_interpolate` parameter.

```mermaid
flowchart TB
    A["Two input frames"] --> B["First interpolation: 1 new frame"]
    B --> C["Total: 3 frames"]
    C --> D["Second interpolation: 2 new frames"]
    D --> E["Total: 5 frames"]
    E --> F["Third interpolation: 4 new frames"]
    F --> G["Total: 9 frames"]
    
    subgraph "Explanation"
        H["For times_to_interpolate = N,\nfinal frame count = 2^N + 1"]
    end
```

The number of output frames is calculated as `2^times_to_interpolate + 1`. For example:
- `times_to_interpolate=1`: 3 frames (original 2 + 1 new)
- `times_to_interpolate=2`: 5 frames (original 2 + 3 new)
- `times_to_interpolate=5`: 33 frames (original 2 + 31 new)

Sources: [eval/interpolator_cli.py:94-98](), [README.md:123-125]()

## High-Resolution Processing

Both command-line interfaces support processing high-resolution images using a patch-based approach. This is controlled by the `--block_height` and `--block_width` parameters.

```mermaid
flowchart LR
    A["High-resolution Input Image"] --> B["Split into Patches"]
    B --> C["Process Each Patch"]
    C --> D["Merge Patches"]
    D --> E["Output High-resolution Image"]
    
    subgraph "Patch Configuration"
        F["block_height=2, block_width=2\nDivides image into 4 patches"]
        G["block_height=3, block_width=2\nDivides image into 6 patches"]
    end
```

When these parameters are set to values greater than 1, the input images are divided into smaller patches:
- Number of patches = `block_height` × `block_width`
- Patch height = Image height ÷ `block_height`
- Patch width = Image width ÷ `block_width`

Each patch is processed separately and then reassembled into the final output image. This allows processing images that would otherwise be too large for GPU memory.

Sources: [eval/interpolator_test.py:61-70](), [eval/interpolator_cli.py:107-116](), [README.md:27-28]()

## Web Interface with Cog

The FILM system includes a [Cog](https://github.com/replicate/cog) interface for web-based deployment in `predict.py`.

```mermaid
flowchart TD
    A["User"] --> |"Upload images\nand parameters"| B["Web Interface"]
    B --> |"API call"| C["predict.py Cog Predictor"]
    
    subgraph "Predictor Class"
        C --> D["Load model in setup()"]
        D --> E["predict() function"]
        E --> |"Single frame mode"| F["interpolate()"]
        E --> |"Multiple frame mode"| G["interpolate_recursively_from_files()"]
        F --> H["Return single PNG"]
        G --> I["Create video with mediapy"]
        I --> J["Return MP4 video"]
    end
    
    H --> K["Web display: Image"]
    J --> L["Web display: Video"]
```

The Cog interface provides the same functionality as the command-line tools but in a web-accessible format. It accepts:

- Two input frames (`frame1` and `frame2`)
- Number of times to interpolate (1-8)

And produces either:
- A single interpolated frame (when `times_to_interpolate=1`)
- A video of interpolated frames (when `times_to_interpolate>1`)

Sources: [predict.py:15-88](), [cog.yaml:1-23]()

## CLI Arguments Reference

Below is a comprehensive table of all command-line arguments available across the different interfaces:

| Argument | Tool | Description | Default |
|----------|------|-------------|---------|
| `--frame1` | interpolator_test | First input frame filepath | Required |
| `--frame2` | interpolator_test | Second input frame filepath | Required |
| `--output_frame` | interpolator_test | Output filepath for interpolated frame | Generated |
| `--pattern` | interpolator_cli | Glob pattern for directories with input frames | Required |
| `--model_path` | Both | Path to the TensorFlow saved model | Required |
| `--times_to_interpolate` | interpolator_cli | Number of recursive interpolations | 5 |
| `--fps` | interpolator_cli | Frames per second for output video | 30 |
| `--align` | Both | Padding alignment factor | 64 |
| `--block_height` | Both | Number of patches along height | 1 |
| `--block_width` | Both | Number of patches along width | 1 |
| `--output_video` | interpolator_cli | Whether to generate a video | False |

Sources: [eval/interpolator_test.py:39-70](), [eval/interpolator_cli.py:85-121]()

## Example Usage

### Single Frame Interpolation

```bash
python3 -m eval.interpolator_test \
  --frame1 photos/one.png \
  --frame2 photos/two.png \
  --model_path pretrained_models/film_net/Style/saved_model \
  --output_frame photos/output_middle.png
```

### Multiple Frame Interpolation with Video

```bash
python3 -m eval.interpolator_cli \
  --pattern "photos" \
  --model_path pretrained_models/film_net/Style/saved_model \
  --times_to_interpolate 6 \
  --output_video
```

### High-Resolution Image Processing

```bash
python3 -m eval.interpolator_test \
  --frame1 photos/highres_one.png \
  --frame2 photos/highres_two.png \
  --model_path pretrained_models/film_net/Style/saved_model \
  --block_height 2 \
  --block_width 2
```

Sources: [README.md:90-125]()

---

