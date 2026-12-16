<!-- source: DeepWiki mcp.deepwiki.com · repo BinceQu/RoboHarness · extra page RTAB-Map SLAM Integration · fetched 2026-11-13 -->

# RTAB-Map SLAM Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [eval/behavior/behavior_interface/rtabmap_slam/__init__.py](eval/behavior/behavior_interface/rtabmap_slam/__init__.py)
- [eval/behavior/behavior_interface/rtabmap_slam/capture.py](eval/behavior/behavior_interface/rtabmap_slam/capture.py)
- [eval/behavior/behavior_interface/rtabmap_slam/client.py](eval/behavior/behavior_interface/rtabmap_slam/client.py)
- [eval/behavior/behavior_interface/rtabmap_slam/global_geometry.py](eval/behavior/behavior_interface/rtabmap_slam/global_geometry.py)
- [eval/behavior/behavior_interface/rtabmap_slam/global_negative.py](eval/behavior/behavior_interface/rtabmap_slam/global_negative.py)
- [eval/behavior/behavior_interface/rtabmap_slam/kornia_sift_detector.py](eval/behavior/behavior_interface/rtabmap_slam/kornia_sift_detector.py)
- [eval/behavior/behavior_interface/rtabmap_slam/kornia_sift_matcher.py](eval/behavior/behavior_interface/rtabmap_slam/kornia_sift_matcher.py)
- [eval/behavior/behavior_interface/rtabmap_slam/live.py](eval/behavior/behavior_interface/rtabmap_slam/live.py)
- [eval/behavior/behavior_interface/rtabmap_slam/map_audit.py](eval/behavior/behavior_interface/rtabmap_slam/map_audit.py)
- [eval/behavior/behavior_interface/rtabmap_slam/native/.gitignore](eval/behavior/behavior_interface/rtabmap_slam/native/.gitignore)
- [eval/behavior/behavior_interface/rtabmap_slam/native/CMakeLists.txt](eval/behavior/behavior_interface/rtabmap_slam/native/CMakeLists.txt)
- [eval/behavior/behavior_interface/rtabmap_slam/native/build_release.sh](eval/behavior/behavior_interface/rtabmap_slam/native/build_release.sh)
- [eval/behavior/behavior_interface/rtabmap_slam/native/build_worker.sh](eval/behavior/behavior_interface/rtabmap_slam/native/build_worker.sh)
- [eval/behavior/behavior_interface/rtabmap_slam/native/environment.yml](eval/behavior/behavior_interface/rtabmap_slam/native/environment.yml)
- [eval/behavior/behavior_interface/rtabmap_slam/native/patches/0001-registration-require-parent-success.patch](eval/behavior/behavior_interface/rtabmap_slam/native/patches/0001-registration-require-parent-success.patch)
- [eval/behavior/behavior_interface/rtabmap_slam/native/patches/0002-deterministic-rtflann-kdtree.patch](eval/behavior/behavior_interface/rtabmap_slam/native/patches/0002-deterministic-rtflann-kdtree.patch)
- [eval/behavior/behavior_interface/rtabmap_slam/native/patches/0003-embedded-torch-skip-python-finalize.patch](eval/behavior/behavior_interface/rtabmap_slam/native/patches/0003-embedded-torch-skip-python-finalize.patch)
- [eval/behavior/behavior_interface/rtabmap_slam/native/patches/0004-external-loop-candidate-metric-verification.patch](eval/behavior/behavior_interface/rtabmap_slam/native/patches/0004-external-loop-candidate-metric-verification.patch)
- [eval/behavior/behavior_interface/rtabmap_slam/native/patches/0005-external-loop-odometry-innovation.patch](eval/behavior/behavior_interface/rtabmap_slam/native/patches/0005-external-loop-odometry-innovation.patch)
- [eval/behavior/behavior_interface/rtabmap_slam/native/patches/0006-external-rgbd-metric-registration-guess.patch](eval/behavior/behavior_interface/rtabmap_slam/native/patches/0006-external-rgbd-metric-registration-guess.patch)
- [eval/behavior/behavior_interface/rtabmap_slam/native/patches/0007-external-metric-transform-direction.patch](eval/behavior/behavior_interface/rtabmap_slam/native/patches/0007-external-metric-transform-direction.patch)
- [eval/behavior/behavior_interface/rtabmap_slam/native/patches/0008-external-candidate-load-payload.patch](eval/behavior/behavior_interface/rtabmap_slam/native/patches/0008-external-candidate-load-payload.patch)
- [eval/behavior/behavior_interface/rtabmap_slam/native/patches/0009-precomputed-occupancy-grid-precedence.patch](eval/behavior/behavior_interface/rtabmap_slam/native/patches/0009-precomputed-occupancy-grid-precedence.patch)

</details>



## Purpose and Scope

The `rtabmap_slam` package provides an independent, evaluator-safe RTAB-Map backend for official BEHAVIOR RGB-D observations. It handles asynchronous live SLAM processing, crash-evident offline capture serialization, GPU-accelerated global geometry seeding and negative novelty proofs, CUDA-backed Kornia SIFT feature extraction and matching, read-only map auditing, and a robust native C++ build system with upstream patches.

Sources: `eval/behavior/behavior_interface/rtabmap_slam/__init__.py:1-38` []()

---

## 1. Architecture & Component Overview

The RTAB-Map integration decouples the simulation thread from the heavy optimization and SLAM graph construction by running a dedicated native worker process (`behavior_rtabmap_worker`). The Python interface communicates with this worker via `RtabmapClient` and manages background frame queuing via `LiveMapper`.

```mermaid
graph TD
    subgraph "Natural Language Space: Simulation Thread"
        A["Simulation Environment"] -->|Queue Observations| B["LiveMapper (live.py)"]
    end
    subgraph "Code Entity Space: Client & Process Management"
        B -->|Command & Frame Packets| C["RtabmapClient (client.py)"]
        C -->|Subprocess I/O| D["behavior_rtabmap_worker"]
    end
    subgraph "GPU Acceleration & Backends"
        D -->|PyDetector API| E["Kornia SIFT Detector (kornia_sift_detector.py)"]
        D -->|PyMatcher API| F["Kornia SIFT Matcher (kornia_sift_matcher.py)"]
    end
```
*Figure 1: RTAB-Map Live Architecture and Process Bridge.*

Sources: `eval/behavior/behavior_interface/rtabmap_slam/client.py:1-188` [], `eval/behavior/behavior_interface/rtabmap_slam/live.py:1-135` []

---

## 2. Capture and Offline Replay

The `capture` module provides a crash-evident writer for offline RGB-D observation bundles. 

`CaptureBundleWriter` [eval/behavior/behavior_interface/rtabmap_slam/capture.py:58-116]() persists continuous, directly replayable observation sequences without requiring direct simulator handles or pose states. It appends head-camera observations and body-frame velocity ticks into `motion.jsonl`, `recording.json`, and an `images/` directory [eval/behavior/behavior_interface/rtabmap_slam/capture.py:92-95](). It implements timing tolerance checks, idle depth compression, and delta keyframe intervals to optimize storage.

```mermaid
graph TD
    subgraph "Code Entity Space: Capture Pipeline"
        A["OfficialObservation"] -->|append_frame| B["CaptureBundleWriter (capture.py)"]
        C["MotionTick"] -->|append_tick| B
        B -->|Write Manifest| D["recording.json"]
        B -->|Write Motion Stream| E["motion.jsonl"]
        B -->|Write Compressed Depth/RGB| F["images/"]
    end
```
*Figure 2: Offline Capture Data Flow.*

Sources: `eval/behavior/behavior_interface/rtabmap_slam/capture.py:1-136` []

---

## 3. GPU Global Geometry and Negative Proofs

Global localization and novelty verification are implemented via CUDA-accelerated modules that operate on frozen occupancy maps and rolling depth scans:

- `GpuGlobalGeometrySeeder` [eval/behavior/behavior_interface/rtabmap_slam/global_geometry.py:158-187]() generates competing whole-map SE(2) orientation and translation candidate seeds on CUDA without mutating persistent map state.
- `GpuGlobalNegativeProver` [eval/behavior/behavior_interface/rtabmap_slam/global_negative.py:164-188]() exhaustively upper-bounds frozen-wall support against a `FrozenWallTarget` [eval/behavior/behavior_interface/rtabmap_slam/global_negative.py:73-87]() to issue a `GlobalNegativeCertificate` [eval/behavior/behavior_interface/rtabmap_slam/global_negative.py:93-137](), certifying whether a scan represents a novel environment.

```mermaid
graph TD
    subgraph "Code Entity Space: GPU Provers"
        A["GridSpec & Observation Scan"] -->|GpuGlobalGeometrySeeder| B["SE(2) Candidate Modes"]
        C["FrozenWallTarget"] -->|GpuGlobalNegativeProver| D["GlobalNegativeCertificate"]
        D -->|Novelty Certified| E["Fail-Closed Map Policy"]
    end
```
*Figure 3: GPU Global Geometry and Negative Proof Execution.*

Sources: `eval/behavior/behavior_interface/rtabmap_slam/global_geometry.py:1-187` [], `eval/behavior/behavior_interface/rtabmap_slam/global_negative.py:1-190` []

---

## 4. Kornia SIFT Detector and Matcher

To replace CPU-bound feature extraction, the integration provides CUDA-only Kornia adapters compliant with RTAB-Map's `PyDetector` and `PyMatcher` APIs:

- `kornia_sift_detector.py`: Implements `init()` [eval/behavior/behavior_interface/rtabmap_slam/kornia_sift_detector.py:42-43]() and `detect()` [eval/behavior/behavior_interface/rtabmap_slam/kornia_sift_detector.py:96-97]() to extract `(Nx3 keypoints, Nx128 descriptors)` using Kornia's `SIFTFeature` on CUDA.
- `kornia_sift_matcher.py`: Implements `init()` [eval/behavior/behavior_interface/rtabmap_slam/kornia_sift_matcher.py:20-26]() and `match()` [eval/behavior/behavior_interface/rtabmap_slam/kornia_sift_matcher.py:103-113]() to perform bounded one-way Lowe-ratio descriptor matching via PyTorch distance matrices (`_torch.cdist`) on GPU.

Sources: `eval/behavior/behavior_interface/rtabmap_slam/kornia_sift_detector.py:1-137` [], `eval/behavior/behavior_interface/rtabmap_slam/kornia_sift_matcher.py:1-152` []

---

## 5. Map Auditing

`audit_map` [eval/behavior/behavior_interface/rtabmap_slam/map_audit.py:121-123]() in `map_audit.py` provides independent, read-only validation of structural maps generated by RTAB-Map. It evaluates trajectory clearance, wall intersections, free ratios, and wall axis coherence, producing a structured `MapAudit` report [eval/behavior/behavior_interface/rtabmap_slam/map_audit.py:32-54]() without modifying the underlying occupancy grid or poses.

Sources: `eval/behavior/behavior_interface/rtabmap_slam/map_audit.py:1-193` []

---

## 6. Native Build, CMake, and Upstream Patches

The native component relies on a dedicated build pipeline located under `eval/behavior/behavior_interface/rtabmap_slam/native/`:

- `CMakeLists.txt` [eval/behavior/behavior_interface/rtabmap_slam/native/CMakeLists.txt:1-20]() configures the `behavior_rtabmap_worker` executable, linking `rtabmap::core`, `SQLite3::SQLite3`, `ZLIB::ZLIB`, and `Ceres::ceres`.
- `build_release.sh` [eval/behavior/behavior_interface/rtabmap_slam/native/build_release.sh:1-187]() automates environment dependency pinning, archive verification against `upstream.lock`, compilation via `build_worker.sh`, and RPATH/shared library validation.
- Upstream patches (`native/patches/`) apply necessary modifications to RTAB-Map source code, including deterministic KD-tree building, embedded PyTorch support, external loop candidate metrics, and precomputed occupancy grid precedence.

Sources: `eval/behavior/behavior_interface/rtabmap_slam/native/CMakeLists.txt:1-21` [], `eval/behavior/behavior_interface/rtabmap_slam/native/build_release.sh:1-188` []

---

