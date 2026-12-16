<!-- source: DeepWiki mcp.deepwiki.com · repo ultralytics/ultralytics · page 7 Solutions and Applications · fetched 2026-11-19 -->

# Solutions and Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/guides/analytics.md](docs/en/guides/analytics.md)
- [docs/en/guides/parking-management.md](docs/en/guides/parking-management.md)
- [docs/en/guides/streamlit-live-inference.md](docs/en/guides/streamlit-live-inference.md)
- [tests/test_solutions.py](tests/test_solutions.py)
- [ultralytics/solutions/ai_gym.py](ultralytics/solutions/ai_gym.py)
- [ultralytics/solutions/analytics.py](ultralytics/solutions/analytics.py)
- [ultralytics/solutions/distance_calculation.py](ultralytics/solutions/distance_calculation.py)
- [ultralytics/solutions/heatmap.py](ultralytics/solutions/heatmap.py)
- [ultralytics/solutions/object_counter.py](ultralytics/solutions/object_counter.py)
- [ultralytics/solutions/parking_management.py](ultralytics/solutions/parking_management.py)
- [ultralytics/solutions/solutions.py](ultralytics/solutions/solutions.py)
- [ultralytics/solutions/speed_estimation.py](ultralytics/solutions/speed_estimation.py)
- [ultralytics/solutions/streamlit_inference.py](ultralytics/solutions/streamlit_inference.py)

</details>



This page provides an overview of the **Ultralytics Solutions** system — a collection of pre-built computer vision applications built on top of YOLO detection and tracking. Each solution extends a shared `BaseSolution` framework that handles model inference, object tracking, region management, and result visualization.

Detailed coverage is in the child pages:
- [Solutions Framework Architecture](#7.1): Documenting `BaseSolution`, `SolutionAnnotator`, `SolutionResults`, and `SolutionConfig`.
- [Computer Vision Solutions](#7.2): Detailed interfaces for `ObjectCounter`, `Heatmap`, `SpeedEstimation`, `DistanceCalculation`, `QueueManagement`, `AIGym`, `ParkingManagement`, `Analytics`, and other specialized classes.
- [Example Applications and Tutorials](#7.3): Jupyter notebook demonstrations, standalone Python scripts, and C++ inference examples.

For information about the core YOLO prediction pipeline, see [Inference and Prediction](#5). For model export options, see [Deployment and Distribution](#8).

## Solutions Architecture Overview

The Solutions system provides a modular framework for building specialized computer vision applications. All solutions inherit from `BaseSolution`, which integrates YOLO model inference, object tracking, region management, and output visualization into a unified interface.

### System Hierarchy and Code Mapping
The following diagram maps high-level solution concepts to their corresponding classes and modules within the `ultralytics/solutions` directory.

```mermaid
graph TD
    subgraph "Interface Layer"
        CLI["yolo solutions <mode>"]
        Streamlit["Inference (streamlit_inference.py)"]
    end

    subgraph "Solutions Framework (solutions.py)"
        BaseSolution["BaseSolution Class"]
        SAnnotator["SolutionAnnotator Class"]
        SResults["SolutionResults Dataclass"]
        SConfig["SolutionConfig Class"]
    end

    subgraph "Concrete Solutions"
        OC["ObjectCounter (object_counter.py)"]
        HM["Heatmap (heatmap.py)"]
        Gym["AIGym (ai_gym.py)"]
        PM["ParkingManagement (parking_management.py)"]
        AN["Analytics (analytics.py)"]
        SE["SpeedEstimator (speed_estimation.py)"]
    end

    subgraph "Core YOLO Engine"
        YOLO["YOLO (engine/model.py)"]
        Track["model.track()"]
    end

    CLI --> OC
    CLI --> HM
    Streamlit --> YOLO
    OC --"inherits"--> BaseSolution
    HM --"inherits"--> OC
    Gym --"inherits"--> BaseSolution
    PM --"inherits"--> BaseSolution
    SE --"inherits"--> BaseSolution
    AN --"inherits"--> BaseSolution
    
    BaseSolution --"uses"--> YOLO
    BaseSolution --"uses"--> SAnnotator
    BaseSolution --"uses"--> SConfig
    BaseSolution --"produces"--> SResults
    YOLO --"calls"--> Track
```
**Diagram: Solutions System Architecture**

Sources: [ultralytics/solutions/solutions.py:21-73](), [ultralytics/solutions/object_counter.py:12-38](), [ultralytics/solutions/heatmap.py:15-36](), [ultralytics/solutions/ai_gym.py:9-31](), [ultralytics/solutions/analytics.py:15-48](), [ultralytics/solutions/speed_estimation.py:11-41]()

## Core Framework Components

### BaseSolution Class
The `BaseSolution` class provides the foundation for all solution implementations. It handles model loading, object tracking, region initialization, and output display [ultralytics/solutions/solutions.py:21-73]().

**Key Responsibilities:**
- **Model Management**: Loads and configures YOLO models via the `YOLO` class, defaulting to `yolo26n.pt` if not specified [ultralytics/solutions/solutions.py:108-111]().
- **Object Tracking**: Extracts and maintains tracking data using `model.track()` within the `extract_tracks` method [ultralytics/solutions/solutions.py:156-181]().
- **Region Management**: Initializes and manages polygonal or linear regions of interest using `shapely` geometries for spatial operations [ultralytics/solutions/solutions.py:84-92]().
- **Configuration**: Uses `SolutionConfig` to merge default settings with user-provided arguments [ultralytics/solutions/solutions.py:82-82]().

Sources: [ultralytics/solutions/solutions.py:21-259](), [ultralytics/solutions/config.py:1-20]()

### SolutionAnnotator and Results
- **SolutionAnnotator**: Extends the base `Annotator` with specialized visualization methods like `draw_region`, `plot_angle_and_count_and_stage`, and `estimate_pose_angle` [ultralytics/solutions/solutions.py:261-648](), [ultralytics/solutions/ai_gym.py:77-105]().
- **SolutionResults**: A dataclass providing a standardized output format containing the annotated image (`plot_im`) and solution-specific metrics like `in_count`, `out_count`, `workout_count`, or `total_tracks` [ultralytics/solutions/solutions.py:651-670]().

## Data Flow Through Solutions

The diagram below illustrates the lifecycle of a single frame as it passes through the solution pipeline, from raw input to annotated result.

```mermaid
sequenceDiagram
    participant Frame as "Input Frame (im0)"
    participant Base as "BaseSolution.extract_tracks()"
    participant YOLO as "YOLO.track()"
    participant Logic as "Solution Logic (e.g. ObjectCounter.process())"
    participant Ann as "SolutionAnnotator"
    participant Res as "SolutionResults"

    Frame->>Base: Pass im0
    Base->>YOLO: model.track(im0, persist=True)
    YOLO-->>Base: Return Results Object
    Base->>Base: extract boxes, track_ids, clss
    Base->>Logic: Update counters/states
    Logic->>Ann: Draw annotations (boxes, regions, text)
    Ann-->>Logic: Return annotated frame
    Logic->>Res: Wrap plot_im + metrics
    Res-->>Frame: Final Output
```
**Diagram: Data Flow and Sequence**

Sources: [ultralytics/solutions/solutions.py:156-181](), [ultralytics/solutions/object_counter.py:137-160](), [ultralytics/solutions/heatmap.py:77-128]()

## Built-in Solutions

### ObjectCounter
Counts objects entering and exiting a defined region. It supports linear counting (crossing a line) and polygonal region counting with directional logic [ultralytics/solutions/object_counter.py:12-38]().
- **Algorithm**: Uses `shapely` to check for intersections between object trajectories and defined regions [ultralytics/solutions/object_counter.py:81-115]().
- **Directional Logic**: Determines inward/outward movement based on coordinate comparisons and track history windows [ultralytics/solutions/object_counter.py:84-125]().

### Heatmap
Generates cumulative heatmaps visualizing object movement density. It extends `ObjectCounter` to add intensity accumulation and colormap overlays [ultralytics/solutions/heatmap.py:15-36]().
- **Algorithm**: Updates a persistent heatmap array using vectorized NumPy operations within a radius of tracked objects [ultralytics/solutions/heatmap.py:54-75]().

### SpeedEstimation
Estimates the speed of tracked objects in real-time video streams [ultralytics/solutions/speed_estimation.py:11-41]().
- **Algorithm**: Calculates speed based on pixel displacement over a history of frames, converted to real-world units (km/h) using a `meter_per_pixel` scale factor and video `fps` [ultralytics/solutions/speed_estimation.py:101-111]().

### AIGym
Monitors workout exercises by tracking pose keypoints and counting repetitions based on joint angles [ultralytics/solutions/ai_gym.py:9-31]().
- **Algorithm**: Calculates the angle between three specified keypoints using `annotator.estimate_pose_angle` and compares them against `up_angle` and `down_angle` thresholds to iterate repetition counts [ultralytics/solutions/ai_gym.py:78-97]().

### Analytics
Provides visual data representation through charts like line, bar, pie, and area plots based on tracking data [ultralytics/solutions/analytics.py:15-48]().
- **Implementation**: Uses `matplotlib` to render graphs which are then merged into the video frames using `cv2.addWeighted` or direct canvas plotting [ultralytics/solutions/analytics.py:55-94](), [ultralytics/solutions/analytics.py:114-136]().

### ParkingManagement
Manages parking occupancy by monitoring user-defined parking zones [ultralytics/solutions/parking_management.py:16-49]().
- **Selection Tool**: Includes `ParkingPtsSelection`, a Tkinter-based UI for defining parking slot coordinates on a reference image and saving them to JSON [ultralytics/solutions/parking_management.py:51-101]().

### Streamlit Inference
Provides a web-based interface for performing real-time object detection, segmentation, and pose estimation [ultralytics/solutions/streamlit_inference.py:18-53]().
- **Interface**: Uses the `streamlit` library to build a dashboard for uploading videos, selecting models, and adjusting confidence/IoU thresholds [ultralytics/solutions/streamlit_inference.py:84-125]().

## Testing and Examples
The solutions system is validated through a comprehensive test suite in `tests/test_solutions.py` which parametrizes various solutions including `ObjectCounter`, `Heatmap`, `SpeedEstimator`, `QueueManager`, `Analytics`, `AIGym`, and `ParkingManagement` [tests/test_solutions.py:46-178]().

Example applications and tutorials cover:
- **Jupyter Notebooks**: Interactive demonstrations for object counting, heatmaps, and tracking.
- **Python Scripts**: Standalone implementations for specific use cases like parking management and workout monitoring.

Sources: [tests/test_solutions.py:1-208](), [ultralytics/solutions/solutions.py:1-670](), [docs/en/guides/parking-management.md:38-111](), [docs/en/guides/analytics.md:36-104]()

---

