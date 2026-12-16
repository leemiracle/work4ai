<!-- source: DeepWiki mcp.deepwiki.com · repo ultralytics/ultralytics · page 12 Object Tracking · fetched 2026-11-19 -->

# Object Tracking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/reference/trackers/track_tracker.md](docs/en/reference/trackers/track_tracker.md)
- [ultralytics/trackers/bot_sort.py](ultralytics/trackers/bot_sort.py)
- [ultralytics/trackers/byte_tracker.py](ultralytics/trackers/byte_tracker.py)
- [ultralytics/trackers/deep_oc_sort.py](ultralytics/trackers/deep_oc_sort.py)
- [ultralytics/trackers/fast_tracker.py](ultralytics/trackers/fast_tracker.py)
- [ultralytics/trackers/oc_sort.py](ultralytics/trackers/oc_sort.py)
- [ultralytics/trackers/track.py](ultralytics/trackers/track.py)
- [ultralytics/trackers/track_tracker.py](ultralytics/trackers/track_tracker.py)
- [ultralytics/trackers/utils/gmc.py](ultralytics/trackers/utils/gmc.py)
- [ultralytics/trackers/utils/kalman_filter.py](ultralytics/trackers/utils/kalman_filter.py)
- [ultralytics/trackers/utils/matching.py](ultralytics/trackers/utils/matching.py)
- [ultralytics/trackers/utils/stracks.py](ultralytics/trackers/utils/stracks.py)

</details>



Object tracking in the Ultralytics YOLO ecosystem extends standard object detection by maintaining unique identifiers (IDs) for objects across consecutive video frames. The system is designed for real-time performance and supports multiple state-of-the-art tracking algorithms that can be seamlessly integrated with detection, segmentation, and pose estimation models.

### System Architecture

The tracking system is built on a modular architecture where the `BasePredictor` in the engine layer interacts with specialized tracker classes. When `mode='track'` is invoked, the system registers specific callbacks to the prediction pipeline to handle tracker initialization and state updates. This is primarily managed by `register_tracker`, which attaches `on_predict_start` and `on_predict_postprocess_end` to the model's lifecycle [ultralytics/trackers/track.py:133-156]().

#### Tracking Workflow Diagram
This diagram illustrates the relationship between the prediction engine and the tracking components, including the association with specific code entities.

```mermaid
graph TD
    subgraph "engine_layer" ["ultralytics/engine/predictor.py"]
        [BasePredictor] -- "triggers" --> [on_predict_start]
        [BasePredictor] -- "triggers" --> [on_predict_postprocess_end]
    end

    subgraph "tracker_dispatch" ["ultralytics/trackers/track.py"]
        [on_predict_start] -- "reads" --> [TRACKER_MAP]
        [on_predict_start] -- "instantiates" --> [BYTETracker]
        [on_predict_start] -- "instantiates" --> [BOTSORT]
        [on_predict_start] -- "instantiates" --> [FASTTracker]
        [on_predict_start] -- "instantiates" --> [OCSORT]
        [on_predict_postprocess_end] -- "calls" --> [tracker.update]
    end

    subgraph "algorithm_implementations" ["ultralytics/trackers/"]
        [BYTETracker] -- "updates" --> [STrack]
        [BOTSORT] -- "updates" --> [BOTrack]
        [TRACKTRACK] -- "updates" --> [TTSTrack]
        [FASTTracker] -- "updates" --> [FastSTrack]
        [OCSORT] -- "updates" --> [OCSortTrack]
    end

    [tracker.update] -- "returns" --> [Results]
```
**Sources:** [ultralytics/trackers/track.py:20-27](), [ultralytics/trackers/track.py:30-90](), [ultralytics/trackers/track.py:92-132](), [ultralytics/trackers/track.py:133-156]()

---

### Tracker Algorithms

Ultralytics provides a diverse suite of tracking algorithms, ranging from motion-based to feature-heavy ReID-enabled systems.

*   **ByteTrack:** Associates nearly every detection box instead of only high-score ones. It uses a two-stage matching process via `matching.linear_assignment` to recover objects from low-confidence detections [ultralytics/trackers/byte_tracker.py:17-51]().
*   **BoT-SORT:** An evolution of ByteTrack that adds Global Motion Compensation (GMC) and optional Re-Identification (ReID) features. It uses `KalmanFilterXYWH` for state estimation [ultralytics/trackers/bot_sort.py:135-154]().
*   **FastTracker:** An occlusion-aware multi-object tracker that uses a bounded ring-buffer of Kalman states (`mean_history`) to roll back state when occlusions are detected [ultralytics/trackers/fast_tracker.py:104-135]().
*   **TrackTrack:** Captures raw pre-NMS predictions via `attach_raw_preds_hook` and uses `_track_aware_nms` to recover detections that tight NMS might have dropped [ultralytics/trackers/track_tracker.py:136-153]().
*   **OC-SORT & Deep OC-SORT:** Observation-Centric trackers that focus on state recovery during long-term occlusions using components like ORU (Observation-centric Re-Update) and OCM (Observation-Centric Momentum) [ultralytics/trackers/oc_sort.py:165-170](), [ultralytics/trackers/deep_oc_sort.py:17-28]().

#### Algorithm Hierarchy and Code Entities
The following diagram maps high-level tracking concepts to their implementation classes and utility components.

```mermaid
graph BT
    subgraph "Math_and_Motion" ["ultralytics/trackers/utils/"]
        [KalmanFilterXYAH] -- "motion_model" --> [STrack]
        [KalmanFilterXYWH] -- "motion_model" --> [BOTrack]
        [GMC] -- "camera_motion" --> [BOTSORT]
        [matching] -- "data_association" --> [BYTETracker]
    end

    subgraph "Track_Units" ["ultralytics/trackers/"]
        [STrack] -- "base_representation" --> [BYTETracker]
        [BOTrack] -- "reid_representation" --> [BOTSORT]
        [BOTrack] -- "inherits" --> [STrack]
        [DeepOCSortTrack] -- "inherits" --> [OCSortTrack]
        [OCSortTrack] -- "inherits" --> [STrack]
        [FastSTrack] -- "inherits" --> [STrack]
    end

    subgraph "Controller_Classes" ["ultralytics/trackers/"]
        [BYTETracker] -- "logic" --> [BOTSORT]
        [BYTETracker] -- "logic" --> [FASTTracker]
        [OCSORT] -- "logic" --> [DeepOCSORT]
    end
```
**Sources:** [ultralytics/trackers/byte_tracker.py:17-51](), [ultralytics/trackers/bot_sort.py:18-49](), [ultralytics/trackers/utils/kalman_filter.py:8-35](), [ultralytics/trackers/utils/gmc.py:13-41](), [ultralytics/trackers/utils/matching.py:18-59](), [ultralytics/trackers/fast_tracker.py:18-43](), [ultralytics/trackers/oc_sort.py:16-27]()

For deep technical details on Kalman filter state vectors, IoU matching, and GMC methods, see **[Tracker Algorithms](#12.1)**.

---

### Tracking Integration and Configuration

Tracking is integrated into the YOLO prediction pipeline via the `model.track()` method. It utilizes the `AutoBackend` for inference and manages tracker instances across video streams.

#### Key Integration Components
| Component | Description | File Reference |
| --- | --- | --- |
| `TRACKER_MAP` | Registry of supported trackers (bytetrack, botsort, fasttrack, deepocsort, etc.). | [ultralytics/trackers/track.py:20-27]() |
| `on_predict_start` | Initializes a tracker for each batch item and sets up ReID hooks or feature extraction. | [ultralytics/trackers/track.py:30-90]() |
| `persist` flag | Determines if tracker states should be reused or cleared between calls. | [ultralytics/trackers/track.py:35-47]() |
| `on_predict_postprocess_end` | Coordinates the `tracker.update` call and result synchronization. | [ultralytics/trackers/track.py:92-132]() |

#### Configuration Parameters
Trackers are governed by YAML configuration files (e.g., `bytetrack.yaml`, `botsort.yaml`) that define thresholds and behavior:
*   **Motion Compensation:** `method` (orb, sift, ecc, sparseOptFlow) in the `GMC` class [ultralytics/trackers/utils/gmc.py:43-84]().
*   **Feature Smoothing:** `alpha` factor for Exponential Moving Average (EMA) of appearance features in `BOTrack` [ultralytics/trackers/bot_sort.py:67-76]().
*   **Occlusion Handling:** Parameters like `occ_cover_thresh` and `mean_history` length for recovering lost targets in `FASTTracker` [ultralytics/trackers/fast_tracker.py:118-131]().

For details on integrating tracking into custom pipelines and modifying YAML settings, see **[Tracking Integration and Configuration](#12.2)**.

**Sources:** [ultralytics/trackers/track.py:30-132](), [ultralytics/trackers/bot_sort.py:67-76](), [ultralytics/trackers/utils/gmc.py:43-84](), [ultralytics/trackers/fast_tracker.py:118-131]()

---

