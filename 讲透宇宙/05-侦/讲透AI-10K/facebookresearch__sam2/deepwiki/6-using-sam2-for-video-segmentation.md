<!-- source: DeepWiki mcp.deepwiki.com · repo facebookresearch/sam2 · page 6 Using SAM2 for Video Segmentation · fetched 2026-11-19 -->

# Using SAM2 for Video Segmentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [notebooks/video_predictor_example.ipynb](notebooks/video_predictor_example.ipynb)
- [sam2/sam2_video_predictor.py](sam2/sam2_video_predictor.py)

</details>



This document provides a comprehensive guide on using SAM2 for video segmentation tasks. It covers how to set up the video predictor, perform interactive segmentation, track objects through videos, and utilize advanced features such as multi-object tracking and performance optimization. For information about image segmentation with SAM2, see [Using SAM2 for Image Segmentation](#5).

## 1. Introduction to SAM2 Video Segmentation

SAM2 extends the Segment Anything Model capabilities to video by treating videos as sequences of frames with temporal consistency. The model uses an efficient memory-based architecture to track objects through frames, allowing for interactive segmentation that propagates through time.

```mermaid
flowchart TD
    subgraph "SAM2 Video Segmentation Process"
        A["Initial Frame Selection"] --> B["Prompt Addition\n(points/box/mask)"]
        B --> C["Generate Initial Segmentation"]
        C --> D["Propagate Through Video"]
        D --> E["Refine with Additional Prompts\n(Optional)"]
        E --> D
    end
```

Sources: [README.md:97-123]()

## 2. Video Predictor Architecture

SAM2 provides two main classes for video segmentation:

1. `SAM2VideoPredictor`: The base predictor for handling user interactions and managing the inference state for video segmentation
2. `SAM2VideoPredictorVOS`: An optimized version that uses PyTorch's compilation feature for accelerated video object segmentation (VOS)

```mermaid
classDiagram
    class SAM2Base {
        +image_encoder
        +memory_attention
        +memory_encoder
        +sam_prompt_encoder
        +sam_mask_decoder
        +forward_image()
        +track_step()
    }
    class SAM2VideoPredictor {
        -fill_hole_area
        -non_overlap_masks
        -clear_non_cond_mem_around_input
        -add_all_frames_to_correct_as_cond
        +init_state()
        +add_new_points_or_box()
        +add_new_mask()
        +propagate_in_video()
        +clear_all_prompts_in_frame()
        +reset_state()
        +remove_object()
    }
    class SAM2VideoPredictorVOS {
        +_compile_all_components()
        +forward_image()
        +_forward_sam_heads()
        +_encode_new_memory()
    }
    SAM2Base <|-- SAM2VideoPredictor
    SAM2VideoPredictor <|-- SAM2VideoPredictorVOS
```

Sources: [sam2/sam2_video_predictor.py:19-40](), [sam2/sam2_video_predictor.py:976-1223]()

## 3. Setting Up the Video Predictor

To use SAM2 for video segmentation, you need to first set up a video predictor with a model configuration and checkpoint.

### 3.1 Loading a Video Predictor

You can load a SAM2 video predictor in two ways:

#### Method 1: From local files
```python
from sam2.build_sam import build_sam2_video_predictor

checkpoint = "./checkpoints/sam2.1_hiera_large.pt"
model_cfg = "configs/sam2.1/sam2.1_hiera_l.yaml"
predictor = build_sam2_video_predictor(model_cfg, checkpoint)
```

#### Method 2: From Hugging Face
```python
from sam2.sam2_video_predictor import SAM2VideoPredictor

predictor = SAM2VideoPredictor.from_pretrained("facebook/sam2-hiera-large")
```

For optimal performance in video segmentation, use the optimized VOS predictor:

```python
from sam2.build_sam import build_sam2_video_predictor

predictor = build_sam2_video_predictor(model_cfg, checkpoint, vos_optimized=True)
```

Sources: [README.md:101-110](), [sam2/sam2_video_predictor.py:101-116]()

### 3.2 Predictor Options

The `SAM2VideoPredictor` accepts several initialization options that affect its behavior:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `fill_hole_area` | Maximum area of holes to fill in mask outputs | 0 |
| `non_overlap_masks` | Apply non-overlapping constraints to output object masks | False |
| `clear_non_cond_mem_around_input` | Whether to clear non-conditioning memory of surrounding frames after adding correction clicks | False |
| `add_all_frames_to_correct_as_cond` | Whether to add frames that receive correction clicks to the conditioning frame list | False |

Sources: [sam2/sam2_video_predictor.py:22-39]()

## 4. Video Segmentation Workflow

### 4.1 Initializing the Video State

The first step is to initialize a state for the video you want to segment. This loads the video and prepares the internal state structure for interactive segmentation.

```python
with torch.inference_mode(), torch.autocast("cuda", dtype=torch.bfloat16):
    state = predictor.init_state("path_to_your_video.mp4")
```

The `init_state` method accepts additional parameters to manage memory usage:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `offload_video_to_cpu` | Whether to offload video frames to CPU memory to save GPU memory | False |
| `offload_state_to_cpu` | Whether to offload inference state to CPU memory (trades speed for memory) | False |
| `async_loading_frames` | Enable asynchronous frame loading | False |

Sources: [sam2/sam2_video_predictor.py:41-99](), [README.md:112-116]()

### 4.2 State Management System

When working with video segmentation in SAM2, an inference state is maintained to track objects across frames. This state structure contains:

```mermaid
flowchart TD
    subgraph "Inference State"
        Video["Video Frames"] --> Features["Cached Features"]
        Features --> Objects["Object Tracking"]
        
        subgraph "Objects"
            ObjMap["Object ID Mappings"]
            InputsPerObj["Inputs Per Object"]
            OutputDict["Output Dictionaries"]
            FramesTracked["Tracked Frames"]
        end
        
        subgraph "Memory Management"
            Device["Device Settings"]
            Constants["Shared Constants"]
        end
    end
    
    Objects --> SegmentedVideo["Segmentation Results"]
```

Sources: [sam2/sam2_video_predictor.py:48-98]()

### 4.3 Adding Prompts

Once the state is initialized, you can add prompts to specify the objects you want to track. The prompts can be points, boxes, or masks.

#### Adding Points or Box Prompts

```python
# Add points with labels (1 for foreground, 0 for background)
frame_idx, object_ids, masks = predictor.add_new_points_or_box(
    state,
    frame_idx=0,         # Frame to add points to
    obj_id=1,            # Unique ID for the object
    points=[[500, 300]], # Coordinates in original video resolution
    labels=[1]           # 1 for foreground, 0 for background
)

# Or add a bounding box
frame_idx, object_ids, masks = predictor.add_new_points_or_box(
    state,
    frame_idx=0,
    obj_id=1,
    box=[300, 200, 500, 400]  # [x1, y1, x2, y2] format
)
```

#### Adding Mask Prompts

```python
# Add a mask (boolean array with shape matching the video resolution)
frame_idx, object_ids, masks = predictor.add_new_mask(
    state,
    frame_idx=0,
    obj_id=1,
    mask=your_mask_array  # Boolean array [H, W]
)
```

Sources: [sam2/sam2_video_predictor.py:160-293](), [sam2/sam2_video_predictor.py:299-381](), [README.md:114-116]()

### 4.4 Propagating Through Video

After adding prompts, you can propagate the segmentation through the video to track the objects. This is done using the `propagate_in_video` method, which returns an iterator yielding segmentation results for each frame.

```python
# Propagate the segmentation through the video
for frame_idx, object_ids, masks in predictor.propagate_in_video(state):
    # Process the segmentation results
    # frame_idx: current frame index
    # object_ids: list of tracked object IDs
    # masks: segmentation masks with shape [num_objects, 1, H, W]
    process_frame(frame_idx, object_ids, masks)
```

The `propagate_in_video` method accepts parameters to control the propagation:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `start_frame_idx` | Starting frame index for propagation | Earliest prompted frame |
| `max_frame_num_to_track` | Maximum number of frames to track | All frames |
| `reverse` | Whether to track in reverse direction | False |

Sources: [sam2/sam2_video_predictor.py:546-630](), [README.md:118-120]()

## 5. Advanced Features

### 5.1 Multi-object Tracking

SAM2 supports tracking multiple objects simultaneously. Each object is assigned a unique `obj_id` when prompts are added.

```mermaid
sequenceDiagram
    participant User
    participant SAM2VideoPredictor
    participant InferenceState
    
    User->>SAM2VideoPredictor: init_state(video_path)
    SAM2VideoPredictor->>InferenceState: Create state
    
    User->>SAM2VideoPredictor: add_new_points_or_box(state, frame_idx, obj_id=1, ...)
    SAM2VideoPredictor->>InferenceState: Add object 1
    
    User->>SAM2VideoPredictor: add_new_points_or_box(state, frame_idx, obj_id=2, ...)
    SAM2VideoPredictor->>InferenceState: Add object 2
    
    User->>SAM2VideoPredictor: propagate_in_video(state)
    SAM2VideoPredictor->>InferenceState: Propagate both objects
    SAM2VideoPredictor-->>User: Return masks for all objects
```

During propagation with multiple objects, the predictor handles all objects independently but applies non-overlapping constraints if the `non_overlap_masks` option is enabled.

Sources: [sam2/sam2_video_predictor.py:118-159](), [sam2/sam2_video_predictor.py:583-630]()

### 5.2 Object Removal

You can remove an object from tracking using the `remove_object` method:

```python
updated_obj_ids, updated_frames = predictor.remove_object(state, obj_id=1)
```

This method returns the updated list of object IDs and a list of frames that were affected by the removal. You can use this information to update your visualization.

Sources: [sam2/sam2_video_predictor.py:866-954]()

### 5.3 Clearing Prompts and Resetting State

You can clear all prompts on a specific frame for an object:

```python
frame_idx, object_ids, masks = predictor.clear_all_prompts_in_frame(state, frame_idx=0, obj_id=1)
```

To completely reset the tracking state for all objects:

```python
predictor.reset_state(state)
```

Sources: [sam2/sam2_video_predictor.py:632-702]()

## 6. Performance Optimization

### 6.1 Using SAM2VideoPredictorVOS for Acceleration

For maximum performance, SAM2 provides `SAM2VideoPredictorVOS`, an optimized version that uses PyTorch's `torch.compile` feature to accelerate video object segmentation.

```python
# When building the predictor, set vos_optimized=True
predictor = build_sam2_video_predictor(model_cfg, checkpoint, vos_optimized=True)
```

This creates a `SAM2VideoPredictorVOS` instance that compiles key components of the model for faster inference. Note that the first compilation may take some time, but subsequent runs will be significantly faster.

```mermaid
flowchart TD
    subgraph "SAM2VideoPredictorVOS Compilation"
        E["image_encoder"]
        ME["memory_encoder"] --> |"torch.compile"| ME_C["Compiled memory_encoder"]
        MA["memory_attention"] --> |"torch.compile"| MA_C["Compiled memory_attention"]
        PE["sam_prompt_encoder"] --> |"torch.compile"| PE_C["Compiled sam_prompt_encoder"]
        MD["sam_mask_decoder"] --> |"torch.compile"| MD_C["Compiled sam_mask_decoder"]
    end
    
    ME_C & MA_C & PE_C & MD_C --> Speedup["Faster Inference"]
```

Sources: [sam2/sam2_video_predictor.py:976-1012](), [README.md:17-19]()

### 6.2 Memory Optimization

SAM2 provides several options to optimize memory usage during video segmentation:

1. **Offloading video frames to CPU**: Set `offload_video_to_cpu=True` when calling `init_state` to keep only the current frame in GPU memory.

2. **Offloading state to CPU**: Set `offload_state_to_cpu=True` to store the inference state on CPU, which trades some speed for lower GPU memory usage.

3. **Mixed precision**: Use `torch.autocast("cuda", dtype=torch.bfloat16)` to run inference in lower precision for faster processing and lower memory usage.

When working with very long videos or limited GPU memory, these options can be combined for optimal performance.

Sources: [sam2/sam2_video_predictor.py:61-76](), [README.md:112-116]()

## 7. Example Workflow

Here's a complete example of using SAM2 for video segmentation:

```python
import torch
from sam2.build_sam import build_sam2_video_predictor
import cv2

# 1. Load the model
checkpoint = "./checkpoints/sam2.1_hiera_large.pt"
model_cfg = "configs/sam2.1/sam2.1_hiera_l.yaml"
predictor = build_sam2_video_predictor(model_cfg, checkpoint, vos_optimized=True)

# 2. Initialize the video state
video_path = "path/to/your/video.mp4"
with torch.inference_mode(), torch.autocast("cuda", dtype=torch.bfloat16):
    state = predictor.init_state(video_path, offload_video_to_cpu=True)
    
    # 3. Add prompts for multiple objects
    # Object 1: Add a bounding box
    predictor.add_new_points_or_box(state, frame_idx=0, obj_id=1, box=[100, 100, 200, 200])
    
    # Object 2: Add points
    predictor.add_new_points_or_box(
        state, frame_idx=0, obj_id=2, 
        points=[[300, 150], [350, 160]], 
        labels=[1, 1]
    )
    
    # 4. Propagate through the video
    for frame_idx, object_ids, masks in predictor.propagate_in_video(state):
        # Process each frame's results
        process_segmentation_results(frame_idx, object_ids, masks)
        
    # 5. Add refinement for object 1 at frame 10
    predictor.add_new_points_or_box(
        state, frame_idx=10, obj_id=1,
        points=[[150, 150]], labels=[1],
        clear_old_points=False  # Keep previous points
    )
    
    # 6. Re-propagate from frame 10
    for frame_idx, object_ids, masks in predictor.propagate_in_video(
        state, start_frame_idx=10
    ):
        # Process updated results
        process_updated_results(frame_idx, object_ids, masks)
```

Sources: [README.md:101-123]()

## 8. Summary

SAM2 provides a powerful framework for interactive video segmentation with the following key capabilities:

1. **Interactive prompting**: Add points, boxes, or masks to specify objects
2. **Temporal propagation**: Track objects through video frames
3. **Multi-object tracking**: Segment and track multiple objects simultaneously
4. **Refinement**: Add correction prompts to improve tracking accuracy
5. **Performance optimization**: Options for speed and memory efficiency

For specific details on performance optimization for video segmentation, see [Performance Optimization](#6.1).

Sources: [README.md:11-21](), [sam2/sam2_video_predictor.py:19-40]()

---

