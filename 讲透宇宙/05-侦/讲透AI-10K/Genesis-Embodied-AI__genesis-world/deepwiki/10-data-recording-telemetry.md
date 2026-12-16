<!-- source: DeepWiki mcp.deepwiki.com · repo Genesis-Embodied-AI/genesis-world · page 10 Data Recording & Telemetry · fetched 2026-11-19 -->

# Data Recording & Telemetry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/rigid/hibernation.py](examples/rigid/hibernation.py)
- [examples/rigid/wrecking_ball.py](examples/rigid/wrecking_ball.py)
- [genesis/options/profiling.py](genesis/options/profiling.py)
- [genesis/recorders/base_recorder.py](genesis/recorders/base_recorder.py)
- [genesis/recorders/file_writers.py](genesis/recorders/file_writers.py)
- [genesis/recorders/trajectory.py](genesis/recorders/trajectory.py)
- [genesis/utils/tools.py](genesis/utils/tools.py)
- [genesis/utils/video_encoder.py](genesis/utils/video_encoder.py)
- [tests/core/test_recorders.py](tests/core/test_recorders.py)
- [tests/rigid/test_serialization.py](tests/rigid/test_serialization.py)
- [tests/utils/assets.py](tests/utils/assets.py)

</details>



The `genesis.recorders` framework provides a unified system for capturing, processing, and visualizing simulation data. It is designed to handle high-frequency telemetry from sensors, camera streams, and internal solver states without significantly impacting simulation performance through the use of asynchronous background processing.

## Framework Architecture

The telemetry system is orchestrated by the `RecorderManager`, which lifecycle-manages various `Recorder` implementations. Users typically interact with this system via `gs.Scene.start_recording()` or `gs.Sensor.start_recording()`.

### Recorder Lifecycle and Management
- **`RecorderManager`**: Central orchestrator that maps `RecorderOptions` to specific `Recorder` classes [genesis/recorders/recorder_manager.py:9-17](). It manages the `build()`, `step()`, `reset()`, and `stop()` lifecycle of all active recorders [genesis/recorders/recorder_manager.py:51-88]().
- **`Recorder` Base Class**: Defines the interface for data collection. It supports an optional sampling frequency (`hz`) which is converted to `_steps_per_sample` based on the simulation `dt` [genesis/recorders/base_recorder.py:36-44]().
- **Async Processing**: When `run_in_thread` is enabled, the recorder initializes a `queue.Queue` and a `threading.Thread` [genesis/recorders/base_recorder.py:146-149](). Data is detached from the backend (e.g., GPU to CPU) at the simulation boundary before being enqueued [genesis/recorders/base_recorder.py:192-200]().
- **Synchronization**: The `sync()` method allows the main thread to block until the background processing queue is empty, ensuring all data is flushed before operations like `reset()` [genesis/recorders/base_recorder.py:160-182]().

### Telemetry Flow Diagram

The following diagram illustrates how data flows from the simulation entities/sensors into the recording backend.

"Telemetry Data Flow"
```mermaid
graph LR
    subgraph "Simulation Space"
        Scene["gs.Scene"]
        Sensor["gs.Sensor"]
        DataFunc["data_func()"]
    end

    subgraph "RecorderManager"
        Manager["RecorderManager"]
        Queue["queue.Queue"]
    end

    subgraph "Processing Space (Background Thread)"
        Proc["Recorder.process()"]
        Writer["File Writer / Plotter"]
    end

    Scene -- "step()" --> Manager
    Sensor -- "provides data" --> DataFunc
    DataFunc -- "yields T" --> Manager
    Manager -- "enqueue (detached)" --> Queue
    Queue -- "dequeue" --> Proc
    Proc -- "output" --> Writer
```
Sources: [genesis/recorders/recorder_manager.py:77-88](), [genesis/recorders/base_recorder.py:121-133](), [genesis/recorders/base_recorder.py:192-200]().

## File Writers

Genesis supports several persistent storage formats for telemetry and visual data. These writers inherit from `BaseFileWriter`, which handles common logic like automatic directory creation and filename incrementing during scene resets via the `save_on_reset` option [genesis/recorders/file_writers.py:22-52]().

| Writer | Primary Use Case | Key Code Entity |
| :--- | :--- | :--- |
| **Video** | Saving camera renders or plot animations via `VideoEncoder` (PyAV). | `VideoFileWriter` [genesis/recorders/file_writers.py:41-86]() |
| **CSV** | Tabular data and sensor readings using `csv.writer`. | `CSVFileWriter` [genesis/recorders/file_writers.py:88-147]() |
| **NPZ** | High-dimensional tensors and bulk simulation state. | `NPZFileWriter` [genesis/recorders/file_writers.py:149-180]() |

For implementation details on hardware-accelerated encoding and buffer management, see **[File Writers (Video, CSV, NPZ)](#10.1)**.

## Live Plotters

The framework includes real-time visualization tools to monitor simulation health and sensor data during execution. These plotters can either display a live window or stream their output directly into a video file by internally adding a `VideoFileWriter` [genesis/recorders/plotters.py:72-93]().

- **Line Plotters**: Support for both `PyQtGraph` (high performance) and `Matplotlib` backends to visualize scalars and vectors [genesis/recorders/plotters.py:30-44]().
- **Specialized Plotters**: Includes `MPLImagePlotter` for 2D data and `MPLVectorFieldPlotter` for visualizing forces or velocities, including curved twist arrows for torque visualization [genesis/recorders/plotters.py:20-23]().
- **Data Management**: The `LinePlotHelper` manages a rolling history buffer based on `history_length` and handles automatic subplot generation for dictionary-based data [genesis/recorders/plotters.py:127-184]().

For details on GUI integration and performance optimization, see **[Live Plotters & Viewer Plugins](#10.2)**.

## Code Entity Map

The following diagram maps the high-level user API to the internal recorder classes and their corresponding configuration options.

"Recorder Entity Mapping"
```mermaid
classDiagram
    class Scene {
        +start_recording(data_func, rec_options)
    }
    class RecorderManager {
        +RECORDER_TYPES_MAP
        +add_recorder()
    }
    class RecorderOptions {
        <<Options>>
        +hz
        +buffer_size
    }
    class VideoFile {
        <<Options>>
        +fps
        +codec
        +bitrate
    }
    class VideoFileWriter {
        <<Recorder>>
        +process()
        +encoder: VideoEncoder
    }

    Scene --> RecorderManager : "manages"
    RecorderManager ..> VideoFileWriter : "instantiates"
    VideoFile --|> BaseFileWriterOptions : "inherits"
    VideoFileWriter ..> VideoFile : "configured by"
```
Sources: [genesis/recorders/recorder_manager.py:19-48](), [genesis/options/recorders.py:21-60](), [genesis/recorders/file_writers.py:41-60]().

## Usage Example: Recording Sensor Data

A typical workflow involves defining a `data_func` that reads from a sensor and passing it to the scene's recording interface. The system handles the conversion of data types (e.g., PyTorch tensors to NumPy arrays) at the sampling boundary.

```python
# Record IMU data to an NPZ file
scene.start_recording(
    data_func=lambda: imu.read()._asdict(),
    rec_options=gs.recorders.NPZFile(filename="imu_data.npz"),
)

# Simultaneously plot the data using Matplotlib
scene.start_recording(
    data_func=lambda: imu.read().lin_acc,
    rec_options=gs.recorders.MPLLinePlot(title="Linear Acceleration"),
)
```
Sources: [tests/core/test_recorders.py:204-208](), [genesis/recorders/base_recorder.py:192-200]().

---

## Child Pages
- **[File Writers (Video, CSV, NPZ)](#10.1)**: Detailed coverage of `VideoFileWriter` (H.264 codec selection, PyAV streaming), `CSVFileWriter` (auto-headers), and `NPZFileWriter` (in-memory buffering).
- **[Live Plotters & Viewer Plugins](#10.2)**: Internals of `PyQtLinePlotter`, `MPLLinePlotter`, `LinePlotHelper` rolling buffers, and viewer interaction plugins.

---

