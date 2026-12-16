<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/ibc · page 6 Utilities and Tools · fetched 2026-11-24 -->

# Utilities and Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ibc/train/get_normalizers.py](ibc/train/get_normalizers.py)
- [ibc/utils/oss_mp4_video_wrapper.py](ibc/utils/oss_mp4_video_wrapper.py)

</details>



This page documents the supporting utilities that enable video recording, data preprocessing, visualization, and testing within the IBC codebase. These tools provide essential infrastructure for training data collection, policy evaluation recording, and development workflows.

For information about the core training pipeline that these utilities support, see [Training Pipeline](#2.3). For details about data collection and policy evaluation, see [Data Collection and Policy Evaluation](#5.2).

## Video Recording System

The IBC codebase includes a comprehensive video recording system built around OpenCV that enables recording policy rollouts and environment interactions. This system is essential for visualizing trained policies and debugging training behavior.

### Video Recording Architecture

```mermaid
graph TB
    subgraph "Environment Integration"
        A[env] --> B["Mp4VideoWrapper"]
        B --> C["env.reset()"]
        B --> D["env.step(action)"]
        B --> E["env.render()"]
    end
    
    subgraph "Video Recording Core"
        B --> F["OssMp4VideoRecorder"]
        F --> G["cv2.VideoWriter"]
        F --> H["add_frame()"]
        F --> I["end_video()"]
    end
    
    subgraph "Configuration"
        J["frame_rate"] --> F
        K["frame_interval"] --> B
        L["video_filepath"] --> F
    end
    
    subgraph "Output"
        G --> M["MP4 Video Files"]
        I --> N["Video Recording Complete"]
    end
```

The `Mp4VideoWrapper` class [ibc/utils/oss_mp4_video_wrapper.py:22-58]() serves as an environment wrapper that intercepts environment interactions and captures frames at specified intervals. The wrapper maintains the standard environment interface while adding video recording capabilities.

Key features of the video recording system:

| Component | Purpose | Key Methods |
|-----------|---------|-------------|
| `Mp4VideoWrapper` | Environment wrapper for video capture | `reset()`, `step()`, `close()` |
| `OssMp4VideoRecorder` | Core video recording implementation | `add_frame()`, `end_video()` |
| Frame processing | Handles codec requirements | RGB to BGR conversion, even dimensions |

### Video Recording Workflow

```mermaid
sequenceDiagram
    participant E as "Environment"
    participant W as "Mp4VideoWrapper"
    participant R as "OssMp4VideoRecorder"
    participant CV as "cv2.VideoWriter"
    
    Note over W: "Initialize with frame_rate, frame_interval, filepath"
    W->>R: "Create OssMp4VideoRecorder"
    
    W->>E: "reset()"
    E->>W: "time_step"
    W->>E: "render()"
    E->>W: "frame"
    W->>R: "add_frame(frame)"
    
    loop "For each step"
        W->>E: "step(action)"
        E->>W: "time_step"
        alt "frame_interval reached"
            W->>E: "render()"
            E->>W: "frame"
            W->>R: "add_frame(frame)"
            R->>CV: "write(processed_frame)"
        end
    end
    
    W->>R: "end_video()"
    R->>CV: "release()"
```

The video recording system handles several technical details automatically:
- **Frame dimension adjustment**: Ensures even width/height for codec compatibility [ibc/utils/oss_mp4_video_wrapper.py:84-91]()
- **Color space conversion**: Converts RGB frames to BGR for OpenCV [ibc/utils/oss_mp4_video_wrapper.py:97]()
- **Buffering**: Uses frame buffering to avoid writing incomplete videos [ibc/utils/oss_mp4_video_wrapper.py:70,98-100]()

Sources: [ibc/utils/oss_mp4_video_wrapper.py:1-105]()

## Data Processing and Normalization

The data processing utilities handle the critical task of normalizing observations and actions for training. The normalization system ensures that neural networks receive properly scaled inputs and that actions are appropriately bounded.

### Normalization Pipeline

```mermaid
graph LR
    subgraph "Raw Data Processing"
        A["train_data"] --> B["flatten_observation()"]
        B --> C["drop_info_and_float_cast()"]
    end
    
    subgraph "Statistics Computation"
        C --> D["stats.compute_dataset_statistics()"]
        D --> E["obs_norm_layer"]
        D --> F["act_norm_layer"]
        D --> G["act_denorm_layer"]
        D --> H["min_actions/max_actions"]
    end
    
    subgraph "Training Data Normalization"
        I["norm_train_data_fn()"] --> J["normalized_obs"]
        I --> K["normalized_act"]
        E --> I
        F --> I
    end
    
    subgraph "Output Structure"
        L["NormalizationInfo"] --> M["obs_norm_layer"]
        L --> N["act_norm_layer"]
        L --> O["act_denorm_layer"]
        L --> P["min_actions"]
        L --> Q["max_actions"]
    end
```

### Core Normalization Functions

The normalization system provides several key functions:

| Function | Purpose | Input/Output |
|----------|---------|--------------|
| `get_normalizers()` | Main entry point for creating normalization layers | Returns `NormalizationInfo` and `norm_train_data_fn` |
| `flatten_observation()` | Flattens nested observation structures | `(obs, action)` → `(flat_obs, action)` |
| `drop_info_and_float_cast()` | Converts data types and handles images | Casts all data to `tf.float32` |

The `get_normalizers()` function [ibc/train/get_normalizers.py:50-105]() serves as the main interface for creating normalization infrastructure. It processes training data to compute statistics and creates TensorFlow layers for normalizing observations and actions during training.

### Data Type Handling

```mermaid
graph TB
    subgraph "Image Data Processing"
        A["Raw Images"] --> B["IMG_KEYS Check"]
        B --> C["tf.image.convert_image_dtype()"]
        C --> D["tf.float32 Images"]
    end
    
    subgraph "Observation Flattening"
        E["Nested Observations"] --> F["tf.nest.flatten()"]
        F --> G["tf.concat()"]
        G --> H["Flat Observations"]
    end
    
    subgraph "Type Conversion"
        I["Mixed Types"] --> J["tf.cast()"]
        J --> K["tf.float32 Data"]
    end
    
    subgraph "Environment-Specific Processing"
        L["env_name"] --> M{"D4RL_TASKS?"}
        M -->|No| N["Apply flatten_observation"]
        M -->|Yes| O["Keep nested structure"]
    end
```

The system handles different data types and environment configurations:
- **Image handling**: Automatically detects and converts image data using `constants.IMG_KEYS` [ibc/train/get_normalizers.py:36-39]()
- **Environment-specific processing**: Special handling for D4RL tasks that require nested observations [ibc/train/get_normalizers.py:61-64]()
- **Flexible batching**: Supports both `num_batches` and `num_samples` parameters for statistics computation [ibc/train/get_normalizers.py:70-73]()

The `NormalizationInfo` namedtuple [ibc/train/get_normalizers.py:44-47]() provides a structured way to pass normalization components between training functions, ensuring consistent data processing throughout the pipeline.

Sources: [ibc/train/get_normalizers.py:1-106]()

## Testing and Development Tools

The IBC codebase includes a comprehensive testing framework to ensure code quality and prevent regressions. The testing system is designed to work with the modular architecture of the codebase.

### Testing Framework Structure

```mermaid
graph TB
    subgraph "Test Execution"
        A["run_tests.sh"] --> B["Automated Test Runner"]
        B --> C["Unit Tests"]
        B --> D["Integration Tests"]
        B --> E["Agent Tests"]
    end
    
    subgraph "Test Categories"
        C --> F["ImplicitBCAgent Tests"]
        C --> G["MseBehavioralCloningAgent Tests"]
        C --> H["MdnBehavioralCloningAgent Tests"]
        D --> I["Environment Integration"]
        D --> J["Policy Evaluation Tests"]
        E --> K["Training Pipeline Tests"]
    end
    
    subgraph "Test Infrastructure"
        L["Test Data"] --> M["Mock Environments"]
        L --> N["Sample Datasets"]
        O["Test Configurations"] --> P["Minimal gin configs"]
        O --> Q["Test parameters"]
    end
```

The testing framework validates core components of the IBC system including agents, policies, environments, and training pipelines. For detailed information about the testing framework and contribution guidelines, see [Testing Framework](#6.2).

### Utility Integration Points

The utilities documented in this page integrate with the broader IBC system at several key points:

```mermaid
graph LR
    subgraph "Training Pipeline Integration"
        A["train_eval.py"] --> B["get_normalizers()"]
        A --> C["Mp4VideoWrapper"]
        B --> D["Normalized Training Data"]
        C --> E["Policy Videos"]
    end
    
    subgraph "Policy Evaluation Integration"
        F["policy_eval.py"] --> G["Video Recording"]
        F --> H["Data Collection"]
        G --> I["Evaluation Videos"]
        H --> J["Training Datasets"]
    end
    
    subgraph "Configuration Integration"
        K["Gin Configs"] --> L["Normalization Parameters"]
        K --> M["Video Recording Settings"]
        L --> N["nested_obs, nested_actions"]
        M --> O["frame_rate, frame_interval"]
    end
```

These utilities provide essential infrastructure that enables the core IBC algorithms to operate effectively while providing visibility into training progress and policy behavior through video recordings and proper data preprocessing.

Sources: Based on system architecture from overall codebase structure and integration patterns observed in [ibc/utils/oss_mp4_video_wrapper.py:1-105](), [ibc/train/get_normalizers.py:1-106]()

---

