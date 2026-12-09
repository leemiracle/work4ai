<!-- source: DeepWiki mcp.deepwiki.com · repo readbeyond/aeneas · page 2 Core Components · fetched 2026-12-09 -->

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aeneas/adjustboundaryalgorithm.py](aeneas/adjustboundaryalgorithm.py)
- [aeneas/exacttiming.py](aeneas/exacttiming.py)
- [aeneas/executetask.py](aeneas/executetask.py)
- [aeneas/globalconstants.py](aeneas/globalconstants.py)
- [aeneas/syncmap/fragmentlist.py](aeneas/syncmap/fragmentlist.py)
- [aeneas/task.py](aeneas/task.py)
- [aeneas/tests/test_exacttiming.py](aeneas/tests/test_exacttiming.py)
- [aeneas/tests/test_syncmapfragmentlist.py](aeneas/tests/test_syncmapfragmentlist.py)

</details>



This page documents the primary building blocks that make up the aeneas audio-text synchronization system. These core components work together to enable precise alignment between audio files and text fragments. If you're looking for details about the alignment algorithm itself, see [Alignment Algorithm](#3).

## System Overview

Aeneas is built around a set of core classes that work together to transform input audio and text into synchronized timing maps:

```mermaid
graph TD
    subgraph "Core Components"
        Task["Task"]
        TaskConfig["TaskConfiguration"]
        ExecuteTask["ExecuteTask"]
        SyncMap["SyncMap"]
        ABA["AdjustBoundaryAlgorithm"]
        TimeRep["Time Representation"]
        SMF["SyncMapFragment"]
        SMFL["SyncMapFragmentList"]
        RuntimeConfig["RuntimeConfiguration"]
    end

    Task --> TaskConfig
    Task --> ExecuteTask
    ExecuteTask --> ABA
    ExecuteTask --> SyncMap
    ABA --> SMF
    ABA --> SMFL
    SMF --> TimeRep
    SMFL --> TimeRep
    ExecuteTask --> RuntimeConfig
```

Sources: [aeneas/task.py](), [aeneas/executetask.py](), [aeneas/adjustboundaryalgorithm.py](), [aeneas/exacttiming.py](), [aeneas/syncmap/fragmentlist.py]()

## Task and TaskConfiguration

The `Task` class is the central unit of work in aeneas. It represents a single audio-text synchronization job and holds references to the input audio file, text file, and the resulting sync map.

```mermaid
classDiagram
    class Task {
        +identifier: str
        +configuration: TaskConfiguration
        +audio_file_path: str
        +audio_file_path_absolute: str
        +audio_file: AudioFile
        +text_file_path: str
        +text_file_path_absolute: str
        +text_file: TextFile
        +sync_map_file_path: str
        +sync_map_file_path_absolute: str
        +sync_map: SyncMap
        +output_sync_map_file()
        +sync_map_leaves()
    }
    
    class TaskConfiguration {
        +config_string: str
        +parameters: dict
        +aba_parameters()
    }
    
    Task --> TaskConfiguration: has
```

Sources: [aeneas/task.py:46-228](), [aeneas/task.py:281-408]()

The `TaskConfiguration` class handles all the configuration parameters for a task, including:

- Input/output options
- Language settings
- Boundary adjustment parameters
- Audio processing options
- Text file format specifications

TaskConfiguration parameters are exposed through a dictionary-like interface. For example:

```python
# Access language configuration
language = task.configuration["language"]

# Access boundary adjustment settings
aba_params = task.configuration.aba_parameters()
```

Sources: [aeneas/task.py:374-408]()

## ExecuteTask Process

The `ExecuteTask` class is responsible for orchestrating the alignment process. It takes a `Task` as input and executes the necessary steps to produce a synchronized map.

```mermaid
flowchart TD
    subgraph "ExecuteTask Process"
        direction TB
        Start(["Start"]) --> LoadTask["Load Task"]
        LoadTask --> ValidateInputs["Validate Inputs"]
        ValidateInputs --> CheckTaskType{"Multi-level\ntext?"}
        
        CheckTaskType -->|"Yes"| MultiLevel["Execute Multi-level Task"]
        CheckTaskType -->|"No"| SingleLevel["Execute Single-level Task"]
        
        SingleLevel --> ExtractMFCC["Extract MFCC from Audio"]
        SingleLevel --> ComputeHeadTail["Compute Head/Tail"]
        ComputeHeadTail --> CreateSynth["Create Synthesizer"]
        CreateSynth --> ExecuteInner["Execute Inner Alignment"]
        ExecuteInner --> CreateSyncMap["Create SyncMap"]
        
        MultiLevel --> ExtractLevelMFCC["Extract MFCC for Each Level"]
        ExtractLevelMFCC --> ComputeLevelHead["Compute Head/Tail (Level 1)"]
        ComputeLevelHead --> ProcessLevels["Process Each Level"]
        ProcessLevels --> CreateMSyncMap["Create SyncMap"]
        
        CreateSyncMap --> End(["End"])
        CreateMSyncMap --> End
    end
```

Sources: [aeneas/executetask.py:72-631]()

The execution process differs depending on whether the text is single-level or multi-level:

### Single-Level Execution
For simple text files, `ExecuteTask` follows a straightforward process:
1. Extract Mel-frequency cepstral coefficients (MFCC) from the real audio
2. Compute head and tail sections of the audio (may be silent or irrelevant portions)
3. Synthesize text using text-to-speech (TTS)
4. Extract MFCC from synthesized audio
5. Align the real and synthesized audio waveforms using Dynamic Time Warping (DTW)
6. Adjust boundaries between text fragments
7. Create and populate the sync map

Sources: [aeneas/executetask.py:185-227]()

### Multi-Level Execution
For hierarchical text (like paragraphs containing sentences containing words), aeneas processes each level separately:
1. Extract MFCC for each level (with different parameters)
2. Compute head and tail for the entire audio
3. Process each level in sequence, passing timing constraints from parent levels to child levels
4. Create a hierarchical sync map

Sources: [aeneas/executetask.py:227-301]()

## Time Representation

Aeneas uses precise time handling through two specialized classes:

```mermaid
classDiagram
    class TimeValue {
        +is_integer: bool
        +geq_multiple()
        +operations: add, sub, mul, div, etc.
    }
    
    class TimeInterval {
        +begin: TimeValue
        +end: TimeValue
        +length: TimeValue
        +has_zero_length: bool
        +contains()
        +inner_contains()
        +overlaps()
        +intersection()
        +offset()
        +is_adjacent_before()
        +is_adjacent_after()
    }
    
    TimeInterval --> TimeValue: contains
```

Sources: [aeneas/exacttiming.py:47-152](), [aeneas/exacttiming.py:153-713]()

### TimeValue
The `TimeValue` class extends Python's `Decimal` type to provide precise time values with arbitrary precision, preventing floating-point errors that could affect alignment quality. It provides arithmetic operations that maintain this precision.

### TimeInterval
The `TimeInterval` class represents a time span with a begin and end point. It provides methods for:
- Checking containment and overlap
- Finding intersections
- Calculating relative positions
- Offsetting time points
- Determining adjacency with other intervals

These timing classes are fundamental to fragment management and boundary adjustment.

Sources: [aeneas/exacttiming.py:153-713]()

## SyncMap and Fragment Representation

Synchronization data is represented through fragments organized in lists:

```mermaid
classDiagram
    class SyncMapFragment {
        +text_fragment: TextFragment
        +interval: TimeInterval
        +fragment_type: int
        +begin: TimeValue
        +end: TimeValue
        +has_zero_length: bool
        +is_head_or_tail: bool
    }
    
    class SyncMapFragmentList {
        +begin: TimeValue
        +end: TimeValue
        +fragments: List[SyncMapFragment]
        +add()
        +sort()
        +offset()
        +remove()
        +fix_zero_length_fragments()
        +move_transition_point()
        +has_zero_length_fragments()
        +has_adjacent_fragments_only()
    }
    
    class SyncMap {
        +fragments_tree: Tree
        +output_format: str
        +write()
        +read()
        +leaves_are_consistent: bool
    }
    
    SyncMapFragmentList --> SyncMapFragment: contains
    SyncMap --> SyncMapFragment: contains
```

Sources: [aeneas/syncmap/fragmentlist.py:37-1250]()

### SyncMapFragment
A `SyncMapFragment` connects a text fragment to its corresponding time interval. Fragments can be of different types:
- Regular fragments (containing text)
- Head fragments (representing time before the first text)
- Tail fragments (representing time after the last text)
- Nonspeech fragments (representing silent periods)

### SyncMapFragmentList
The `SyncMapFragmentList` manages a collection of fragments, ensuring they:
- Do not overlap in time (except at boundaries)
- Stay within the overall time span of the audio
- Can be properly sorted, offset, and adjusted

This class provides methods to fix issues like zero-length fragments and manage transitions between fragments.

Sources: [aeneas/syncmap/fragmentlist.py:37-630]()

## Boundary Adjustment

The `AdjustBoundaryAlgorithm` class provides methods to fine-tune the boundaries between text fragments, improving the quality of the synchronization.

```mermaid
flowchart TD
    subgraph "Boundary Adjustment Process"
        Start(["Start"]) --> ConvertBoundaries["Convert boundary indices\nto fragment list"]
        ConvertBoundaries --> ProcessZeroLength["Process fragments\nwith zero length"]
        ProcessZeroLength --> ProcessNonspeech["Process long\nnonspeech fragments"]
        ProcessNonspeech --> ApplyAlgorithm["Apply selected\nadjustment algorithm"]
        ApplyAlgorithm --> Smooth["Smooth fragment list"]
        Smooth --> End(["End"])
    end
```

Sources: [aeneas/adjustboundaryalgorithm.py:236-311]()

### Available Adjustment Algorithms

The system supports several boundary adjustment algorithms:

| Algorithm | Description | Use Case |
|-----------|-------------|----------|
| `AUTO` | Keep boundaries as determined by DTW | Good baseline results |
| `AFTERCURRENT` | Set boundary a fixed time after current fragment | When you need a pause after each fragment |
| `BEFORENEXT` | Set boundary a fixed time before next fragment | When you need a pause before each fragment |
| `OFFSET` | Move all boundaries by a fixed offset | For global timing adjustments |
| `PERCENT` | Set boundary at X% of nonspeech intervals | For natural-sounding transitions |
| `RATE` | Adjust to keep text rate below threshold | For controlling reading speed |
| `RATEAGGRESSIVE` | More aggressive rate adjustment | For strict reading speed limits |

Sources: [aeneas/adjustboundaryalgorithm.py:64-227](), [aeneas/adjustboundaryalgorithm.py:474-633]()

The boundary adjustment process:
1. Converts boundary indices to a fragment list
2. Processes fragments with zero length (if configured)
3. Identifies and processes long nonspeech intervals
4. Applies the selected adjustment algorithm
5. Smooths the fragment list by handling nonspeech fragments and fixing boundaries

Sources: [aeneas/adjustboundaryalgorithm.py:236-469]()

## Runtime Configuration

The `RuntimeConfiguration` class provides operational settings for the alignment process, separate from task-specific configuration. It controls:

- Dynamic Time Warping (DTW) algorithm parameters
- MFCC extraction settings
- Text-to-speech (TTS) engine selection
- C extension usage for performance optimization
- Voice Activity Detection (VAD) parameters

```mermaid
flowchart TD
    subgraph "RuntimeConfiguration Usage"
        Task["Task"] --> ExecTask["ExecuteTask"]
        RuntimeConfig["RuntimeConfiguration"] --> ExecTask
        RuntimeConfig --> AudioProc["Audio Processing"]
        RuntimeConfig --> TTS["Text-to-Speech"]
        RuntimeConfig --> DTW["Dynamic Time Warping"]
        RuntimeConfig --> VAD["Voice Activity Detection"]
        RuntimeConfig --> CExtensions["C Extensions"]
    end
```

The runtime configuration is passed to the `ExecuteTask` instance and propagated to the various components that need it.

Sources: [aeneas/executetask.py:86-88](), [aeneas/executetask.py:146-153]()

## Component Interactions

The following diagram shows how the core components interact during the alignment process:

```mermaid
sequenceDiagram
    participant Client
    participant Task
    participant ExecuteTask
    participant AudioFileMFCC
    participant TextFile
    participant Synthesizer
    participant DTWAligner
    participant ABA as AdjustBoundaryAlgorithm
    participant SyncMap
    
    Client->>Task: Create with configuration
    Client->>ExecuteTask: Load task
    Client->>ExecuteTask: execute()
    
    ExecuteTask->>AudioFileMFCC: Extract MFCC from audio
    ExecuteTask->>AudioFileMFCC: Compute head/tail
    
    ExecuteTask->>Synthesizer: Create
    ExecuteTask->>Synthesizer: synthesize(text_file)
    Synthesizer-->>ExecuteTask: Return synthesized audio
    
    ExecuteTask->>AudioFileMFCC: Extract MFCC from synthesized audio
    
    ExecuteTask->>DTWAligner: Create with real and synth MFCCs
    ExecuteTask->>DTWAligner: compute_boundaries()
    DTWAligner-->>ExecuteTask: Return boundary indices
    
    ExecuteTask->>ABA: adjust(boundary_indices)
    ABA->>ABA: Create SyncMapFragmentList
    ABA->>ABA: Process zero-length fragments
    ABA->>ABA: Process nonspeech fragments
    ABA->>ABA: Apply adjustment algorithm
    ABA-->>ExecuteTask: Return adjusted fragments
    
    ExecuteTask->>SyncMap: Create with fragments
    ExecuteTask->>Task: Assign sync_map
    
    Client->>Task: output_sync_map_file()
```

Sources: [aeneas/executetask.py:135-183](), [aeneas/executetask.py:360-404]()

## Summary

The core components of aeneas work together to provide a flexible and powerful audio-text synchronization system:

- **Task and TaskConfiguration** define what needs to be synchronized and how
- **ExecuteTask** orchestrates the synchronization process
- **TimeValue and TimeInterval** ensure precise timing representation
- **SyncMapFragment and SyncMapFragmentList** organize and manage the fragments
- **AdjustBoundaryAlgorithm** fine-tunes the synchronization boundaries
- **RuntimeConfiguration** controls operational aspects of the synchronization

These components form the foundation upon which the more specialized parts of aeneas are built, such as the alignment algorithm (see [Alignment Algorithm](#3)) and the TTS integration (see [Text-to-Speech Integration](#4)).

---

