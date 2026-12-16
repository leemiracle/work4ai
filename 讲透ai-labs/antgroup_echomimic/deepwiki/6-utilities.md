<!-- source: DeepWiki mcp.deepwiki.com · repo antgroup/echomimic · page 6 Utilities · fetched 2026-11-19 -->

# Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/prompts/animation_pose_acc.yaml](configs/prompts/animation_pose_acc.yaml)
- [src/utils/step_func.py](src/utils/step_func.py)
- [src/utils/util.py](src/utils/util.py)

</details>



## Overview

This document details the utility functions used throughout the EchoMimic system. These utilities support various operations from random seed management to video processing and diffusion model calculations. The utilities are primarily located in the `src/utils` directory and provide core functionality used by the main pipelines and components described in [System Architecture](#2) and [Pipelines](#3).

```mermaid
graph TD
    subgraph "EchoMimic Utilities"
        A["General Utilities"]
        B["Video Processing"]
        C["Image Processing"]
        D["Model Management"]
        E["Diffusion Step Functions"]
    end

    A --> A1["seed_everything()"]
    A --> A2["import_filename()"]
    
    B --> B1["save_videos_from_pil()"]
    B --> B2["save_videos_grid()"]
    B --> B3["read_frames()"]
    B --> B4["get_fps()"]
    
    C --> C1["crop_and_pad()"]
    
    D --> D1["delete_additional_ckpt()"]
    
    E --> E1["get_alpha()"]
    E --> E2["psuedo_velocity_wrt_noisy_and_timestep()"]
    E --> E3["origin_by_velocity_and_sample()"]
```

Sources: [src/utils/util.py:1-165](), [src/utils/step_func.py:1-37]()

## General Utilities

### Random Seed Management

The `seed_everything()` function ensures reproducibility across runs by setting fixed random seeds for Python's `random` module, NumPy, PyTorch CPU, and PyTorch CUDA operations.

```python
def seed_everything(seed):
    torch.manual_seed(seed)
    torch.cuda.manual_seed_all(seed)
    np.random.seed(seed % (2**32))
    random.seed(seed)
```

### Dynamic Module Import

The `import_filename()` function allows dynamic loading of Python modules from file paths, which is useful for loading configuration or custom components at runtime.

```python
def import_filename(filename):
    spec = importlib.util.spec_from_file_location("mymodule", filename)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module
```

Sources: [src/utils/util.py:16-32]()

## Video Processing Utilities

The video processing utilities handle the creation, manipulation, and analysis of video files within the EchoMimic system.

### Video Saving Functions

```mermaid
flowchart TD
    A["PIL Images"] --> B["save_videos_from_pil()"]
    C["Tensor Videos"] --> D["save_videos_grid()"]
    D --> B
    
    B --> E{{"Format?"}}
    E -->|"MP4"| F["av.VideoFrame\nEncoder"]
    E -->|"GIF"| G["PIL GIF\nSaver"]
    
    F --> H["Output Video"]
    G --> H
    
    I["Video Path"] --> J["read_frames()"]
    I --> K["get_fps()"]
    
    J --> L["PIL Image\nSequence"]
    K --> M["FPS Value"]
```

Sources: [src/utils/util.py:51-128]()

#### Converting PIL Images to Videos

`save_videos_from_pil()` converts a sequence of PIL images into either an MP4 video or a GIF animation:

- For MP4, it uses the PyAV library with the H.264 codec
- For GIF, it uses PIL's built-in GIF creation capabilities
- Audio can be optionally added to videos (through post-processing)

#### Creating Video Grids

`save_videos_grid()` arranges multiple videos in a grid layout:

- Takes tensor videos in format [batch, channel, time, height, width]
- Rearranges to [time, batch, channel, height, width] to process frame by frame
- Creates grid for each timestep using `torchvision.utils.make_grid`
- Optionally rescales pixel values from [-1,1] to [0,1]
- Saves the resulting grid video

#### Reading Video Frames

`read_frames()` extracts individual frames from a video file:

- Uses PyAV to demux and decode video packets
- Converts frames to PIL Image objects
- Returns a list of PIL Images representing each frame

#### Getting Video FPS

`get_fps()` retrieves the frames per second rate from a video file:

- Opens the video container with PyAV
- Extracts the average rate from the video stream
- Returns the FPS value

Sources: [src/utils/util.py:51-128]()

## Image Processing Utilities

### Face Cropping

The `crop_and_pad()` function performs intelligent face cropping to ensure a square output:

1. Takes an image and rectangle coordinates (x0, y0, x1, y1)
2. Ensures coordinates are within image boundaries
3. Calculates the smallest square that can contain the face
4. Centers the square on the face region
5. Returns the cropped square image and the new coordinates

This function is particularly important for the face animation pipeline as it prepares facial images for processing by the model.

```mermaid
flowchart TD
    A["Input Image\n+ Face Rectangle"] --> B["Validate\nCoordinates"]
    B --> C["Calculate\nCenter Point"]
    C --> D["Create Square\nBounding Box"]
    D --> E["Crop Image\nto Square"]
    E --> F["Return Cropped Image\n+ New Coordinates"]
```

Sources: [src/utils/util.py:131-165]()

## Model Management Utilities

### Checkpoint Management

The `delete_additional_ckpt()` function manages disk space by keeping only a specified number of recent checkpoints:

1. Finds all directories starting with "checkpoint-" in the given path
2. If the number exceeds the specified limit, sorts them by checkpoint number
3. Deletes the oldest checkpoints to maintain only the specified number

This is particularly useful during training to prevent excessive disk usage while preserving recent model states.

Sources: [src/utils/util.py:35-48]()

## Diffusion Step Functions

These utilities support the core diffusion process in the EchoMimic animation pipeline. They handle the mathematical operations needed for the diffusion model's forward and reverse processes.

```mermaid
flowchart TD
    A["Diffusion\nTimestep"] --> B["get_alpha()"]
    B --> C["Alpha Values"]
    
    D["Noisy Images"] --> E["psuedo_velocity_wrt_noisy_and_timestep()"]
    F["Noisy Images (Previous)"] --> E
    G["Alphas Cumprod"] --> E
    H["Timestep"] --> E
    I["Timestep Previous"] --> E
    E --> J["Pseudo Velocity"]
    
    J --> K["origin_by_velocity_and_sample()"]
    D --> K
    G --> K
    H --> K
    K --> L["Predicted Original Sample"]
```

Sources: [src/utils/step_func.py:1-37]()

### Alpha Value Calculation

`get_alpha()` retrieves alpha values from the cumulative product of alphas based on the current timestep. It handles special cases where timestep is less than zero.

### Pseudo-Velocity Calculation

`psuedo_velocity_wrt_noisy_and_timestep()` calculates the pseudo-velocity between two consecutive noisy states in the diffusion process. This is a key component in the denoising diffusion implicit models (DDIM) sampling process.

### Original Sample Prediction

`origin_by_velocity_and_sample()` predicts the original (clean) sample given the current noisy sample and the calculated velocity. This function is used in the reverse diffusion process to gradually denoise the image.

These diffusion utilities work with the DDIMScheduler component mentioned in the [Core Components](#2.1) section to implement the denoising process for generating temporally coherent video frames.

Sources: [src/utils/step_func.py:4-36]()

## Integration with EchoMimic System

The utility functions described above are used throughout the EchoMimic system to support various operations:

1. **Pipeline Integration**: The video processing utilities are used by the [Audio2VideoPipeline](#3.1) and [AudioPose2VideoPipeline](#3.2) to generate the final output videos.

2. **Face Processing**: The image processing utilities support the [Face Detection and Processing](#2.3) component by providing cropping functionality.

3. **Diffusion Process**: The diffusion step functions are integrated with the denoising UNet and diffusion scheduler to implement the core animation generation process.

4. **Configuration Management**: The dynamic module import is used to load configuration settings for the various components of the system.

The utilities form an essential foundation that enables the higher-level components of EchoMimic to function effectively and efficiently.

---

