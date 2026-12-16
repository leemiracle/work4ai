<!-- source: DeepWiki mcp.deepwiki.com · repo KaiyangZhou/pytorch-vsumm-reinforce · page 5 Analysis and Visualization · fetched 2026-12-07 -->

# Analysis and Visualization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [parse_json.py](parse_json.py)
- [parse_log.py](parse_log.py)
- [summary2video.py](summary2video.py)
- [visualize_results.py](visualize_results.py)

</details>



## Purpose and Scope

This section covers the comprehensive analysis and visualization ecosystem provided by the pytorch-vsumm-reinforce system. The analysis tools enable researchers to monitor training progress, examine per-video performance, evaluate model outputs, and generate final video summaries from machine-generated selections.

The analysis system processes various training artifacts including log files, reward histories, model checkpoints, and evaluation results to produce visualizations and video outputs. For specific implementation details of individual components, see [Training Analysis](#5.1), [Reward Analysis](#5.2), [Results Visualization](#5.3), and [Video Generation](#5.4).

## Analysis Pipeline Overview

The analysis ecosystem transforms training and evaluation artifacts into interpretable visualizations and video outputs through a series of specialized tools.

```mermaid
flowchart TD
    subgraph "Training Artifacts"
        A["log_train.txt"]
        B["rewards.json"]
        C["model.pth.tar"]
    end
    
    subgraph "Evaluation Artifacts"
        D["results.h5"]
        E["frame_directory/"]
    end
    
    subgraph "Analysis Tools"
        F["parse_log.py"]
        G["parse_json.py"]
        H["visualize_results.py"]
        I["summary2video.py"]
    end
    
    subgraph "Output Visualizations"
        J["overall_reward.png"]
        K["epoch_reward_X.png"]
        L["score_X.png"]
        M["summary.mp4"]
    end

    A --> F
    B --> G
    D --> H
    D --> I
    E --> I
    
    F --> J
    G --> K
    H --> L
    I --> M
```

Sources: [parse_log.py:1-55](), [parse_json.py:1-45](), [visualize_results.py:1-38](), [summary2video.py:1-44]()

## Command-Line Analysis Tools

Each analysis tool provides a command-line interface for processing specific artifact types. The tools follow consistent patterns for input validation, output generation, and file handling.

```mermaid
graph TD
    subgraph "parse_log.py Interface"
        A1["--path log_train.txt"]
        A2["movingaverage()"]
        A3["overall_reward.png"]
    end
    
    subgraph "parse_json.py Interface"
        B1["--path rewards.json"]
        B2["--idx video_index"]
        B3["epoch_reward_X.png"]
    end
    
    subgraph "visualize_results.py Interface"
        C1["--path results.h5"]
        C2["score comparison plots"]
        C3["score_X.png files"]
    end
    
    subgraph "summary2video.py Interface"
        D1["--path results.h5"]
        D2["--frm-dir frame_directory"]
        D3["--fps --width --height"]
        D4["summary.mp4"]
    end
    
    A1 --> A2
    A2 --> A3
    
    B1 --> B3
    B2 --> B3
    
    C1 --> C2
    C2 --> C3
    
    D1 --> D4
    D2 --> D4
    D3 --> D4
```

Sources: [parse_log.py:25-27](), [parse_json.py:26-28](), [visualize_results.py:7-10](), [summary2video.py:8-17]()

## Training Progress Analysis

The system provides tools to analyze training progress through reward tracking and smoothing. The `parse_log.py` tool extracts reward values from training logs and applies moving average smoothing to reduce variance.

### Key Components

| Component | Function | Input | Output |
|-----------|----------|-------|---------|
| `movingaverage()` | Smooths reward curves | Raw reward values | Smoothed values |
| Regex extraction | Parses log files | `log_train.txt` | Reward floats |
| Matplotlib plotting | Generates curves | Smoothed rewards | PNG files |

The reward extraction uses the pattern `'reward ([\.\deE+-]+)'` to capture floating-point reward values from log lines, handling scientific notation and negative values.

Sources: [parse_log.py:20-24](), [parse_log.py:35-44](), [parse_log.py:49-54]()

## Per-Video Reward Analysis

The `parse_json.py` tool enables analysis of individual video performance throughout training. It reads reward histories stored in JSON format and generates per-video reward curves.

### Video Selection and Processing

The tool accepts a video index parameter to select which video's rewards to visualize from the JSON file containing all video reward histories. The same moving average smoothing is applied to reduce variance in per-video reward curves.

| Parameter | Purpose | Default |
|-----------|---------|----------|
| `--idx` | Video index selection | 0 |
| Window size | Moving average window | 8 epochs |

Sources: [parse_json.py:26-35](), [parse_json.py:37-44]()

## Results Visualization

The `visualize_results.py` tool processes HDF5 evaluation results to create score comparison plots. It generates side-by-side visualizations comparing ground truth scores with machine-generated scores for each video.

### Score Comparison Format

Each visualization contains:
- Top subplot: Ground truth scores (red)
- Bottom subplot: Machine scores (blue) 
- Title: Video identifier and F-score performance
- Output: `score_X.png` files for each video

The tool iterates through all videos in the results file and generates individual comparison plots, providing visual assessment of model performance against human annotations.

Sources: [visualize_results.py:15-36]()

## Video Generation Pipeline

The `summary2video.py` tool converts binary summary selections into actual video files by processing frame directories and encoding selected frames into MP4 format.

### Frame Processing Workflow

```mermaid
flowchart LR
    A["results.h5"] --> B["machine_summary"]
    C["frame_directory/"] --> D["000001.jpg to NNNNNN.jpg"]
    B --> E["Binary selection array"]
    D --> F["Individual frame files"]
    E --> G["Selected frame indices"]
    F --> G
    G --> H["cv2.VideoWriter"]
    H --> I["summary.mp4"]
```

### Video Configuration Parameters

| Parameter | Purpose | Default |
|-----------|---------|---------|
| `--fps` | Output frame rate | 30 |
| `--width` | Frame width | 640 |
| `--height` | Frame height | 480 |
| `--save-name` | Output filename | `summary.mp4` |

The frame naming convention expects zero-padded 6-digit filenames starting from `000001.jpg`. The tool resizes frames to specified dimensions and writes selected frames to the output video using OpenCV's VideoWriter with MP4V codec.

Sources: [summary2video.py:19-28](), [summary2video.py:30-44]()

## Common Analysis Patterns

All analysis tools follow consistent patterns for robustness and usability:

### File Validation
- Path existence checking using `osp.exists()`
- File extension validation for expected formats
- Error handling with descriptive messages

### Output Management
- Automatic output directory creation when needed
- Consistent naming conventions for generated files
- Files saved to same directory as input by default

### Matplotlib Configuration
- Backend set to 'Agg' for headless operation
- Consistent plot styling and labeling
- Automatic figure cleanup with `plt.close()`

These patterns ensure the analysis tools work reliably in both interactive and batch processing environments.

Sources: [parse_log.py:29-33](), [parse_json.py:31-33](), [summary2video.py:31-32]()

---

