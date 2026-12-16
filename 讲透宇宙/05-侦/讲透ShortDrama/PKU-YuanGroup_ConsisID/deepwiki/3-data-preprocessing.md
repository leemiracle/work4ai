<!-- source: DeepWiki mcp.deepwiki.com · repo PKU-YuanGroup/ConsisID · page 3 Data Preprocessing · fetched 2026-11-12 -->

# Data Preprocessing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- data_preprocess/README.md
- data_preprocess/step1_get_bbox_pose.py
- data_preprocess/step2_split_bbox_pose.py
- data_preprocess/step3_get_refine_track.py
- data_preprocess/step4_get_mask.py

</details>



The ConsisID data preprocessing pipeline transforms raw video data into structured training datasets required for identity-preserving text-to-video generation. This document explains the complete pipeline from video collection to final training dataset preparation, including face detection, track ID assignment, segmentation mask generation, and captioning.

## Pipeline Overview

The preprocessing system consists of 7 sequential steps that transform raw videos into training-ready data with annotations for identity preservation. Each step builds upon the results of previous steps to create a comprehensive dataset with person identities, segmentation masks, and descriptive captions.

```mermaid
flowchart TD
    A["Raw Videos"] --> B["Step 0: Scene Detection<br>(Optional)"]
    B --> C["Step 1: Face/Head/Person Detection"]
    C --> D["Step 2: Video Segmentation"]
    D --> E["Step 3: Track ID Assignment"]
    E --> F["Step 4: Mask Generation"]
    F --> G["Step 5: Video Captioning"]
    G --> H["Step 6: Data Organization"]
    H --> I["Final Training Dataset"]

    subgraph "Input"
        A
    end

    subgraph "Object Detection"
        C
    end

    subgraph "Identity Preservation"
        E
        F
    end

    subgraph "Annotation"
        G
    end

    subgraph "Output"
        I
    end
```

Sources: [data_preprocess/README.md:1-110]()

## Step 0: Scene Detection (Optional)

The first preprocessing step uses PySceneDetect to split input videos into single-scene clips, ensuring data purity by avoiding scene transitions that could confuse the model training.

**Implementation:**
```bash
python step0_split_transition.py
```

This step is optional and can be skipped if working with already clean, single-scene video clips.

Sources: [data_preprocess/README.md:49-55]()

## Step 1: Multi-view Face Filtering

Internet-sourced videos often contain only brief segments with facial content. This step uses YOLO models to detect faces, heads, and persons in each frame, as well as pose information to identify valid frames for training.

```mermaid
flowchart TD
    A["Input Videos"] --> B["YOLO Detection"]
    B --> C1["Face Detection<br>(step1_yolov8_face.pt)"]
    B --> C2["Head Detection<br>(step1_yolov8_head.pt)"]
    B --> C3["Person Detection<br>(yolo11l.pt)"]
    B --> C4["Pose Estimation<br>(yolo11l-pose.pt)"]
    
    C1 --> D["Detection JSON"]
    C2 --> D
    C3 --> D
    C4 --> D
    
    D --> E["Frame-by-Frame<br>Detection Data"]
```

**Implementation:**
```bash
python step1_get_bbox_pose.py
```

The script processes each video file in parallel and creates JSON files containing detection results for each frame. Detection includes:
- Face bounding boxes with confidence scores
- Head bounding boxes with confidence scores
- Person bounding boxes with confidence scores
- Pose keypoints for each detected person

Sources: [data_preprocess/README.md:58-64](), [data_preprocess/step1_get_bbox_pose.py:1-96]()

## Step 2: Video Segmentation

Using the detection results from Step 1, this stage identifies and extracts continuous segments with good facial visibility. The process involves:

1. Identifying frames with valid face detections
2. Extracting segments with consistent face presence
3. Filtering segments based on head and person detections
4. Splitting videos into subsegments that meet quality criteria

```mermaid
flowchart TB
    A["Detection JSON"] --> B["Extract Frames<br>with Face Detections"]
    B --> C["Form Continuous<br>Segments"]
    C --> D["Filter by Size<br>and Quality"]
    D --> E["Split Video<br>into Segments"]
    
    subgraph "Validation Criteria"
        F["Face Size Check"]
        G["Face-Head-Person<br>Consistency"]
        H["Minimum Segment<br>Length (49 frames)"]
        I["Pose Validation"]
    end
    
    F --> C
    G --> D
    H --> D
    I --> D
```

**Implementation:**
```bash
python step2_split_bbox_pose.py
```

Key functions in this step:
- `extract_useful_frames`: Identifies continuous segments with valid face detections
- `is_valid_frame`: Checks if a frame has sufficient facial keypoints visible
- `merge_segments`: Combines face and pose information to create final segments
- `process_and_save_video`: Extracts and saves valid video segments

Sources: [data_preprocess/README.md:58-64](), [data_preprocess/step2_split_bbox_pose.py:1-264]()

## Step 3: Track ID Assignment

For videos with multiple individuals, this step assigns unique identifiers to each person across all frames, enabling identity-consistent training. This is crucial for the identity-preserving capabilities of the ConsisID model.

```mermaid
flowchart TD
    A["Detection JSONs"] --> B["Estimate<br>Number of People"]
    B --> C["Assign Track IDs<br>Based on IoU"]
    C --> D["Refine Assignments<br>Across Frames"]
    D --> E["JSON with<br>Consistent Track IDs"]
    
    subgraph "Track ID Assignment Algorithm"
        F["Box IoU Matching"]
        G["Person-Head-Face<br>Association"]
        H["Temporal Consistency<br>Checking"]
    end
    
    F --> C
    G --> C
    H --> D
```

**Implementation:**
```bash
python step3_get_refine_track.py
```

This step processes the JSON files containing detection information and adds `new_track_id` fields to each detected object. The algorithm:

1. Estimates the number of unique people in the video
2. Assigns track IDs based on IoU (Intersection over Union) matching
3. Associates faces and heads with person detections
4. Refines track IDs to ensure temporal consistency

Key functions:
- `compute_iou`: Calculates the IoU between two bounding boxes
- `estimate_num_people`: Determines the number of unique individuals
- `assign_track_ids`: Core algorithm for ID assignment
- `refine`: Post-processes assigned IDs for consistency

Sources: [data_preprocess/README.md:66-72](), [data_preprocess/step3_get_refine_track.py:1-273]()

## Step 4: Mask Generation

This step uses the Segment Anything 2 (SAM-2) model to generate segmentation masks for each detected person's face, head, and body. These masks are used during training to apply the Dynamic Mask Loss for better identity preservation.

```mermaid
flowchart TD
    A["Track ID JSONs"] --> B["Identify Best<br>Bounding Boxes"]
    B --> C["SAM-2 Initialization"]
    C --> D["Process Each<br>Object Track"]
    D --> E["Generate Masks<br>for All Frames"]
    E --> F["Save Mask Images<br>and Metadata"]
    
    subgraph "SAM-2 Processing"
        G["Point/Box<br>Initialization"]
        H["Video Propagation"]
        I["Instance Segmentation"]
    end
    
    G --> D
    H --> E
    I --> E
```

**Implementation:**
```bash
python step4_get_mask.py
```

For each tracked object, the script:
1. Selects the highest-confidence bounding box
2. Initializes SAM-2 with the box (and optionally points)
3. Propagates the segmentation through the entire video
4. Saves frame-by-frame mask images and metadata

Key functions:
- `find_max_confidence_bbox`: Identifies best boxes for initialization
- `process_single_json`: Processes one video's detected objects
- `video_predictor.add_new_points_or_box`: Initializes SAM-2 with detection
- `video_predictor.propagate_in_video`: Generates masks for all frames

Sources: [data_preprocess/README.md:74-80](), [data_preprocess/step4_get_mask.py:1-376]()

## Step 5: Video Captioning

The captioning step uses the Qwen2-VL multimodal large language model to generate descriptive captions for each video segment, incorporating visual content and metadata information.

```mermaid
flowchart TD
    A["Processed Videos"] --> B["Qwen2-VL<br>Model Loading"]
    B --> C["Extract Video<br>Frames"]
    C --> D["Generate Caption<br>from Frames"]
    D --> E["Incorporate<br>Video Metadata"]
    E --> F["Save Caption<br>JSON Files"]
```

**Implementation:**
```bash
python step5_get_caption.py
python step6_get_video_info.py
```

These scripts:
1. Extract key frames from the video segments
2. Use Qwen2-VL to generate detailed captions based on visual content
3. Combine captions with video metadata (resolution, duration, etc.)
4. Save caption information in JSON format

Sources: [data_preprocess/README.md:82-89]()

## Step 6: Data Organization

The final step organizes all processed data into a standardized directory structure required for training the ConsisID model. This includes creating a summary text file listing all training samples.

```mermaid
flowchart TD
    A["Processed Data"] --> B{"Organize into<br>Standard Structure"}
    B --> C1["captions/"]
    B --> C2["dataname_1/videos/"]
    B --> C3["dataname_1/refine_bbox_jsons/"]
    B --> C4["dataname_1/track_masks_data/"]
    
    C1 --> D["Create total_train_data.txt"]
    C2 --> D
    C3 --> D
    C4 --> D
    
    D --> E["Final Training<br>Dataset"]
```

The expected directory structure is:

```
📦 datasets/
├── 📂 captions/
│   ├── 📄 dataname_1.json
│   ├── 📄 dataname_2.json
├── 📂 dataname_1/
│   ├── 📂 refine_bbox_jsons/
│   ├── 📂 track_masks_data/
│   ├── 📂 videos/
├── 📂 dataname_2/
│   ├── 📂 refine_bbox_jsons/
│   ├── 📂 track_masks_data/
│   ├── 📂 videos/
├── ...
├── 📄 total_train_data.txt
```

The `total_train_data.txt` file follows this format:
```
#video_path,caption_path,dataset_name
dataname_videos,dataname_captions.json,dataname
...
```

This organization allows the training system to efficiently access all required components during model training.

Sources: [data_preprocess/README.md:91-121]()

## Complete Data Processing Pipeline

The entire preprocessing workflow transforms raw videos into organized datasets with identity information, segmentation masks, and captions, ready for training the ConsisID model.

```mermaid
flowchart TD
    A["Raw Videos"] --> B["step0_split_transition.py<br>Scene Detection"]
    B --> C["step1_get_bbox_pose.py<br>Object Detection"]
    C --> D["step2_split_bbox_pose.py<br>Video Segmentation"]
    D --> E["step3_get_refine_track.py<br>Track ID Assignment"]
    E --> F["step4_get_mask.py<br>SAM2 Mask Generation"]
    F --> G["step5_get_caption.py<br>Qwen2-VL Captioning"]
    G --> H["step6_get_video_info.py<br>Metadata Collection"]
    H --> I["Processed Training Data"]
    
    subgraph "Input Processing"
        A
        B
    end
    
    subgraph "Detection & Segmentation"
        C
        D
        E
        F
    end
    
    subgraph "Annotation & Organization"
        G
        H
        I
    end
```

This comprehensive pipeline ensures that the ConsisID model can be trained with high-quality data that preserves identity information across video frames, enabling identity-consistent text-to-video generation.

Sources: [data_preprocess/README.md:1-127]()

## Required Models and Dependencies

The preprocessing pipeline relies on several pretrained models:

| Step | Model | Purpose |
|------|-------|---------|
| 1 | `step1_yolov8_face.pt` | Face detection |
| 1 | `step1_yolov8_head.pt` | Head detection |
| 1 | `yolo11l.pt` | Person detection |
| 1 | `yolo11l-pose.pt` | Pose estimation |
| 4 | `sam2.1_hiera_large.pt` | Segmentation masks |
| 5 | `Qwen2-VL-7B-Instruct` | Caption generation |

These models are automatically downloaded during preprocessing if not present in the specified model directory.

Sources: [data_preprocess/README.md:11-45](), [data_preprocess/step1_get_bbox_pose.py:61-78](), [data_preprocess/step4_get_mask.py:368-373]()

---

